import os

class DefaultConfig:
    PORT: int = 3978
    APP_ID: str = os.environ.get("MicrosoftAppId", "")
    APP_PASSWORD: str = os.environ.get("MicrosoftAppPassword", "")
    AZURE_ENDPOINT: str = os.environ.get("MicrosoftAIServiceEndpoint", "")
    AZURE_KEY: str = os.environ.get("MicrosoftAPIKey", "")
    