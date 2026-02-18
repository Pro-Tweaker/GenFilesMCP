from requests import get
from io import BytesIO
import logging

logger = logging.getLogger("GenFilesMCP")

def download_file(url: str, token: str, file_id: str) -> BytesIO:
    """
    Download a file from the specified URL with the provided token and file ID.
    Args:
        url (str): The base URL from which the file will be downloaded.
        token (str): The authorization token for the request.
        file_id (str): The ID of the file to be downloaded.
    """
    logger.info(f"Starting file download - file_id: {file_id}")
    # Ensure the URL ends with '/api/v1/files/'
    url = f'{url}/api/v1/files/{file_id}/content'
    logger.debug(f"Download URL: {url}")

    # Prepare headers and files for the request
    headers = {
        'Authorization': token,
        'Accept': 'application/json'
    }
    logger.debug("Headers prepared for file download request")
    
    # Send the GET request
    response = get(url, headers=headers)
    logger.debug(f"Download response status code: {response.status_code}")

    if response.status_code != 200:
        logger.error(f"Error downloading the file: HTTP {response.status_code}")
        return {"error":{"message": f'Error downloading the file: {response.status_code}'}}
    else:
        logger.info(f"File downloaded successfully - file_id: {file_id}")
        return BytesIO(response._content)