import asyncio
import os
from dotenv import load_dotenv
from xai_sdk import AsyncClient

load_dotenv()

async def main():
    api_key = os.getenv('XAI_API_KEY')
    mgmt_key = os.getenv('XAI_MANAGEMENT_API_KEY')
    print(f'Using API Key starting with: {api_key[:5] if api_key else None}')
    print(f'Using Mgmt Key starting with: {mgmt_key[:5] if mgmt_key else None}')
    
    try:
        client = AsyncClient(api_key=api_key, management_api_key=mgmt_key)
        print('Attempting to list collections...')
        colls = await client.collections.list()
        # The result might be an async generator or a list depending on SDK version
        # Try to iterate or print
        print('Collections:', colls)
    except Exception as e:
        print(f'Error occurred: {e}')

if __name__ == '__main__':
    asyncio.run(main())
