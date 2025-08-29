import os
import streamlit as st
import pywhatkit
import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import tempfile
from openai import OpenAI
from twilio.rest import Client
import instabot
import tweepy
from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_KEY")
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_FROM = os.getenv("TWILIO_FROM")
MAIL_AUTH = os.getenv("MAIL_AUTHKEY")
GMAIL = os.getenv("GMAIL")
INSTA_USER = os.getenv("INSTA_USERNAME")
INSTA_PASS = os.getenv("INSTA_PASSWORD")
TWITTER_KEYS = {
    "consumer_key": os.getenv("TWITTER_CONSUMER_KEY"),
    "consumer_secret": os.getenv("TWITTER_CONSUMER_SECRET"),
    "access_token": os.getenv("TWITTER_ACCESS_TOKEN"),
    "access_token_secret": os.getenv("TWITTER_ACCESS_TOKEN_SECRET")
}

st.set_page_config(layout="centered", page_title="Multi-Tool AI Assistant")
tabs = st.sidebar.radio("Select Tool", ["Caption Generator", "Call Bot", "Email Sender", "Instagram Poster", "Twitter Poster", "WhatsApp Sender"])

def caption_generator():
    st.title("📸 Caption Generator")
    model = OpenAI(api_key=GEMINI_KEY, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
    platform = st.selectbox("Platform", ["Instagram", "Twitter", "LinkedIn"])
    context = st.text_area("Caption Context", "Exploring AI with my latest project - coding the future.")

    def get_caption(context, platform):
        msg = [
            {"role": "system", "content": "You are an AI caption helper... 5 liner only."},
            {"role": "user", "content": f"Caption context: {context} for {platform}"}
        ]
        res = model.chat.completions.create(model="gemini-2.5-flash", messages=msg)
        return str(res.choices[0].message.content)

    if st.button("Generate Caption"):
        st.info(get_caption(context, platform))


def call_bot():
    st.title("📞 Make a Phone Call")
    phone = st.text_input("Enter recipient number (with +country code)", "+919999999999")
    if st.button("Call Now"):
        try:
            client = Client(TWILIO_SID, TWILIO_TOKEN)
            call = client.calls.create(
                twiml="<Response><Say>Hello from your assistant</Say></Response>",
                to=phone,
                from_=TWILIO_FROM
            )
            st.success(f"Call placed! SID: {call.sid}")
        except Exception as e:
            st.error(f"Failed to call: {e}")


def email_sender():
    st.title("✉️ Email Sender")
    to_addrs = st.text_input("To")
    subject = st.text_input("Subject")
    content = st.text_area("Body")

    if st.button("Send Email"):
        msg = MIMEMultipart()
        msg['From'] = GMAIL
        msg['To'] = to_addrs
        msg['Subject'] = subject
        msg.attach(MIMEText(content, 'plain'))
        try:
            with smtplib.SMTP("smtp.gmail.com", port=587) as sm:
                sm.starttls()
                sm.login(GMAIL, MAIL_AUTH)
                sm.send_message(msg)
            st.success(f"Email sent to {to_addrs}")
        except Exception as e:
            st.error(f"Error: {e}")


def instagram_poster():
    st.title("📸 Instagram Poster")
    uploaded_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
    caption = st.text_area("Caption", "This is a test post.")

    if st.button("Post on Instagram"):
        if uploaded_file:
            bot = instabot.Bot()
            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                img_path = tmp_file.name
            try:
                bot.login(username=INSTA_USER, password=INSTA_PASS)
                if bot.upload_photo(img_path, caption=caption):
                    st.success("Posted successfully!")
                else:
                    st.error("Upload failed.")
            except Exception as e:
                st.error(f"Error: {e}")
            finally:
                bot.logout()
                os.remove(img_path)
        else:
            st.warning("Please upload an image.")


def twitter_poster():
    st.title("🐦 Twitter Poster")
    tweet_text = st.text_area("Tweet Text", "Test tweet from Streamlit!")
    tweet_img = st.file_uploader("Optional Image", type=["jpg", "jpeg", "png"])

    if st.button("Tweet"):
        try:
            client = tweepy.Client(**TWITTER_KEYS)
            auth_v1 = tweepy.OAuth1UserHandler(**TWITTER_KEYS)
            api_v1 = tweepy.API(auth_v1)
            media_ids = []

            if tweet_img:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                    tmp.write(tweet_img.read())
                    tmp_path = tmp.name
                media = api_v1.media_upload(tmp_path)
                media_ids.append(media.media_id)
                os.remove(tmp_path)

            tweet = client.create_tweet(text=tweet_text, media_ids=media_ids or None)
            tweet_id = tweet.data.get("id")
            st.success(f"Tweeted! [View Tweet](https://twitter.com/user/status/{tweet_id})")
        except Exception as e:
            st.error(f"Tweet failed: {e}")


def whatsapp_sender():
    st.title("📱 WhatsApp Sender")
    phone = st.text_input("Phone number with country code", "+919999999999")
    message = st.text_area("Message", "Hello from your assistant!")
    now = datetime.datetime.now()

    if st.button("Send Now"):
        try:
            pywhatkit.sendwhatmsg_instantly(phone, message, now.hour, now.minute + 1)
            st.success("Message sent!")
        except Exception as e:
            st.error(f"Error sending: {e}")


if tabs == "Caption Generator":
    caption_generator()
elif tabs == "Call Bot":
    call_bot()
elif tabs == "Email Sender":
    email_sender()
elif tabs == "Instagram Poster":
    instagram_poster()
elif tabs == "Twitter Poster":
    twitter_poster()
elif tabs == "WhatsApp Sender":
    whatsapp_sender()
