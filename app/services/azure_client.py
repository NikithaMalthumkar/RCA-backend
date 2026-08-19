from azure.identity import DefaultAzureCredential


class AzureClient:

    def __init__(self):

        self.credential = DefaultAzureCredential()