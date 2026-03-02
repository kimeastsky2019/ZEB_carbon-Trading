import asyncio
import os
from dotenv import load_dotenv
from xai_sdk import AsyncClient

load_dotenv()

async def main():
    api_key = os.getenv('XAI_API_KEY')
    mgmt_key = os.getenv('XAI_MANAGEMENT_API_KEY')
    
    print('--- Test 1: Current Config ---')
    try:
        client = AsyncClient(api_key=api_key, management_api_key=mgmt_key)
        await client.collections.list()
        print('SUCCESS')
    except Exception as e:
        print(f'FAILED: {e}')

    print('\n--- Test 2: API Key as Mgmt Key ---')
    try:
        client = AsyncClient(api_key=api_key, management_api_key=api_key)
        await client.collections.list()
        print('SUCCESS')
    except Exception as e:
        print(f'FAILED: {e}')

if __name__ == '__main__':
    asyncio.run(main())
