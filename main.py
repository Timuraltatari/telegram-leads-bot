import logging
import os
from dotenv import load_dotenv
from telegram import Update, InputFile
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import easyocr
from openai import OpenAI
from supabase import create_client, Client
from PIL import Image
import numpy as np
import io
import asyncio
import uuid
import json

# Load environment variables
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Set up logging
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize EasyOCR reader
# It's recommended to load the reader once to avoid re-loading models for each image
# Specify languages, e.g., ['en', 'ru'] for English and Russian
reader = easyocr.Reader(['en', 'ru']) 

# Initialize OpenAI client
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=OPENROUTER_API_KEY)

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
supabase_storage_client = supabase.storage

user_photo_albums = {} # Global dictionary to store photos for albums

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
async def upload_to_supabase_storage(image_bytes: io.BytesIO, filename: str) -> str:
    """Uploads an image to Supabase Storage and returns its public URL."""
    try:
        bucket_name = "leads"
        path_on_storage = f"{{uuid.uuid4()}}_{{filename}}" # Use UUID for unique filenames
        
        # Upload file
        # Reset the buffer position to the beginning before uploading
        image_bytes.seek(0)
        res = supabase_storage_client.from_(bucket_name).upload(
            file=image_bytes.getvalue(),
            path=path_on_storage,
            file_options={"content-type": "image/jpeg"} # Assuming JPEG, can be dynamic
        )

        # Get public URL
        # Supabase storage returns the URL in the 'publicURL' key of the response
        public_url_response = supabase_storage_client.from_(bucket_name).get_public_url(path_on_storage)
        if isinstance(public_url_response, dict) and 'data' in public_url_response and 'publicUrl' in public_url_response['data']:
            return public_url_response['data']['publicUrl']
        elif isinstance(public_url_response, str):
            return public_url_response # Fallback for older supabase-py versions if it returns direct URL
        else:
            raise Exception(f"Could not retrieve public URL: {public_url_response}")
    except Exception as e:
        logger.error(f"Error uploading to Supabase Storage: {e}")
        raise

async def process_album(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Processes a collected album of photos after the timeout."""
    global user_photo_albums
    job_context = context.job.data # job_context will contain media_group_id and chat_id
    media_group_id = job_context["media_group_id"]
    chat_id = job_context["chat_id"]
    
    album_data = user_photo_albums.pop(media_group_id, None)

    if not album_data:
        logger.warning(f"Album data for {media_group_id} not found, possibly already processed.")
        return

    photos_to_process = album_data["photos"]
    all_extracted_text = []
    all_image_urls = []

    await context.bot.send_message(chat_id=chat_id, text="Processing your album...")

    try:
        for photo_info in photos_to_process:
            photo_bytes_buffer = photo_info["bytes"]
            original_filename = photo_info["filename"]
            
            # Upload to Supabase Storage
            image_url = await upload_to_supabase_storage(photo_bytes_buffer, original_filename)
            all_image_urls.append(image_url)

            # Perform OCR on each image for more comprehensive text
            image = Image.open(photo_bytes_buffer)
            image_np = np.array(image)
            result = reader.readtext(image_np)
            extracted_text = "\n".join([text for (bbox, text, prob) in result])
            if extracted_text:
                all_extracted_text.append(extracted_text)
        
        full_text_for_gpt = "\n\n---\n\n".join(all_extracted_text)

        if not full_text_for_gpt:
            await context.bot.send_message(chat_id=chat_id, text="No text found in any of the album images. Please try another set of images.")
            return

        await context.bot.send_message(chat_id=chat_id, text=f"Text extracted from album: \n```\n{full_text_for_gpt[:1000]}...\n```\nAnalyzing with OpenAI...")

        # Analyze text with OpenAI GPT
        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": """You are an AI assistant designed to extract lead information from advertising text. \n                 Extract the following fields: 'company_name', 'phone', 'product', 'location', 'contact' (WhatsApp, Instagram, or Email).\n                 If a field is not found, return its value as null.\n                 Return the output as a JSON object."""},
                {"role": "user", "content": f"Extract lead information from this text: {full_text_for_gpt}"}
            ]
        )
        
        extracted_data = response.choices[0].message.content
        lead_data = json.loads(extracted_data)

        # Add image URLs to lead data
        lead_data["image_url"] = json.dumps(all_image_urls) # Store as JSON string

        # Store in Supabase
        data, count = supabase.table("leads").insert(lead_data).execute()

        await context.bot.send_message(chat_id=chat_id, text="✅ Added to DB")

    except Exception as e:
        logger.error(f"Error processing album for media_group_id {media_group_id}: {e}", exc_info=True)
        await context.bot.send_message(chat_id=chat_id, text=f"An error occurred while processing album: {e}")
    user = update.effective_user
    await update.message.reply_html(
        f"Hi {user.mention_html()}! Send me a screenshot of an ad from Threads.",
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming photos (screenshots)."""
    if not update.message.photo:
        await update.message.reply_text("Please send an image.")
        return

    await update.message.reply_text("Processing your image...")

    try:
        # Get the largest photo
        photo_file = await update.message.photo[-1].get_file()
        photo_bytes = io.BytesIO()
        await photo_file.download_to_memory(photo_bytes)
        photo_bytes.seek(0)

        # Perform OCR
        image = Image.open(photo_bytes)
        # EasyOCR expects a NumPy array
        image_np = np.array(image)
        result = reader.readtext(image_np)
        extracted_text = "\n".join([text for (bbox, text, prob) in result])

        if not extracted_text:
            await update.message.reply_text("No text found in the image. Please try another image.")
            return

        await update.message.reply_text(f"Text extracted: \n```\n{extracted_text[:1000]}...\n```\nAnalyzing with OpenAI...")

        # Analyze text with OpenAI GPT
        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",  # Using openai/gpt-4o-mini from OpenRouter for lower cost and speed
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": """You are an AI assistant designed to extract lead information from advertising text.
                 Extract the following fields: 'company_name', 'phone', 'product', 'location', 'contact' (WhatsApp, Instagram, or Email).
                 If a field is not found, return its value as null.
                 Return the output as a JSON object."""},
                {"role": "user", "content": f"Extract lead information from this text: {extracted_text}"}
            ]
        )
        
        extracted_data = response.choices[0].message.content
        import json
        lead_data = json.loads(extracted_data)

        # Store in Supabase
        data, count = supabase.table("leads").insert(lead_data).execute()

        await update.message.reply_text("✅ Added to DB")

    except Exception as e:
        logger.error(f"Error processing image: {e}", exc_info=True)
        await update.message.reply_text(f"An error occurred: {e}")

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).job_queue(True).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main()
