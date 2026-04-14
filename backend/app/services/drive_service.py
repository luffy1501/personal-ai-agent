
import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from app.config import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI
import io

# Define the scopes
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

class DriveService:
    def __init__(self):
        if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET or not GOOGLE_REDIRECT_URI:
            # Determine which variables are missing for better error messaging
            missing = []
            if not GOOGLE_CLIENT_ID: missing.append("GOOGLE_CLIENT_ID")
            if not GOOGLE_CLIENT_SECRET: missing.append("GOOGLE_CLIENT_SECRET")
            if not GOOGLE_REDIRECT_URI: missing.append("GOOGLE_REDIRECT_URI")
            print(f"Warning: Google Drive credentials not fully configured. Missing: {', '.join(missing)}")

    def get_auth_url(self):
        """Generates the authorization URL."""
        if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
            raise ValueError("Google Client ID and Secret are required.")

        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
            redirect_uri=GOOGLE_REDIRECT_URI
        )
        
        auth_url, _ = flow.authorization_url(prompt='consent', access_type='offline')
        return auth_url

    def get_credentials_from_code(self, code: str):
        """Exchanges the authorization code for credentials."""
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
            redirect_uri=GOOGLE_REDIRECT_URI
        )
        
        flow.fetch_token(code=code)
        return flow.credentials

    def list_files(self, credentials_json: str, limit: int = 10):
        """Lists files from Google Drive."""
        creds = Credentials.from_authorized_user_info(json.loads(credentials_json), SCOPES)
        
        # Refresh if expired
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())

        service = build('drive', 'v3', credentials=creds)

        results = service.files().list(
            pageSize=limit, fields="nextPageToken, files(id, name, mimeType, size, modifiedTime)").execute()
        items = results.get('files', [])
        return items

    def get_file_metadata(self, credentials_json: str, file_id: str):
        """Fetches metadata (name, mimeType) for a single Drive file."""
        creds = Credentials.from_authorized_user_info(json.loads(credentials_json), SCOPES)
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
        service = build('drive', 'v3', credentials=creds)
        return service.files().get(fileId=file_id, fields='id,name,mimeType').execute()

    def download_file(self, credentials_json: str, file_id: str):
        """Downloads a file from Google Drive."""
        creds = Credentials.from_authorized_user_info(json.loads(credentials_json), SCOPES)
        
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())

        service = build('drive', 'v3', credentials=creds)
        
        request = service.files().get_media(fileId=file_id)
        file_io = io.BytesIO()
        downloader = MediaIoBaseDownload(file_io, request)
        
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        
        file_io.seek(0)
        return file_io

drive_service = DriveService()
