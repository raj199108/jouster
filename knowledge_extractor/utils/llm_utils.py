from google.oauth2 import service_account
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

from configuration.config import OPENAI_API_KEY, GCP_CREDS


class LLMUtils:

    async def get_model(self, provider, model, **kwargs):
        if provider == "openai":
            model_obj = ChatOpenAI(model=model, openai_api_key=OPENAI_API_KEY, **kwargs)
        elif provider == "google":
            credentials = service_account.Credentials.from_service_account_info(GCP_CREDS)
            model_obj = ChatGoogleGenerativeAI(model=model, credentials=credentials, **kwargs)

        return model_obj

    async def invoke_model(self, provider, model, prompt):
        model_obj = await self.get_model(provider, model)
        return model_obj.invoke(prompt)
