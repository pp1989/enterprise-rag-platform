from b2sdk.v2 import InMemoryAccountInfo
from b2sdk.v2 import B2Api
from app.core.config import get_settings

settings = get_settings()
class CloudAuthService:

    def __init__(self):

        info = InMemoryAccountInfo()

        self.b2_api = B2Api(info)

        self.b2_api.authorize_account(
            "production",
            settings.B2_KEY_ID,           
            settings.B2_APPLICATION_KEY_ID
        )  
    
    def download_file(self, file_url) -> bytes:
        try:
            bucket = self.b2_api.get_bucket_by_name(settings.B2_BUCKET_NAME)
            print(f"Retrieving file info for URL: {bucket}")
            file_info = bucket.get_file_info_by_name(file_url)
            print(f"Downloading file from URL: {file_info}")
            return bucket.download_file_by_id(file_info['fileId']).read()
        except Exception as e:
            print(f"Error downloading file: {e}")
            raise RuntimeError(f"Failed to download file with URL {file_url}: {e}")
             