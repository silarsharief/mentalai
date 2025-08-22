#!/usr/bin/env python3
"""
Script to view conversation history from PostgreSQL database
"""
import asyncio
import asyncpg
import msgpack
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def decode_langchain_message(ext_data):
    """Decode LangChain message from msgpack ExtType"""
    try:
        # Decode the binary data inside ExtType
        decoded = msgpack.unpackb(ext_data.data, raw=False)
        
        # LangChain messages are typically tuples: (module, class, data)
        if isinstance(decoded, tuple) and len(decoded) >= 3:
            module = decoded[0]
            class_name = decoded[1]
            data = decoded[2]
            
            if isinstance(data, dict) and 'content' in data:
                return {
                    'type': class_name,
                    'content': data['content']
                }
        
        return {'type': 'unknown', 'content': str(decoded)}
    
    except Exception as e:
        return {'type': 'error', 'content': f'Decode error: {e}'}

async def view_conversations():
    """View all conversations stored in PostgreSQL"""
    
    # Database connection
    conn = await asyncpg.connect(
        host=os.getenv('PSQL_HOST', 'localhost'),
        port=int(os.getenv('PSQL_PORT', 5432)),
        user=os.getenv('PSQL_USERNAME', 'whatsapp_user'),
        password=os.getenv('PSQL_PASSWORD', 'whatsapp_password'),
        database=os.getenv('PSQL_DATABASE', 'whatsapp_ai_db')
    )
    
    try:
        # Get all conversation threads
        threads = await conn.fetch("""
            SELECT DISTINCT thread_id, COUNT(*) as message_count 
            FROM checkpoint_blobs 
            WHERE channel = 'messages' 
            GROUP BY thread_id 
            ORDER BY message_count DESC
        """)
        
        print("🤖 WhatsApp AI Agent - Conversation History")
        print("=" * 60)
        
        for thread in threads:
            thread_id = thread['thread_id']
            message_count = thread['message_count']
            
            print(f"\n📱 Thread ID: {thread_id}")
            print(f"📊 Messages: {message_count}")
            print("=" * 60)
            
            # Get the latest message blob for this thread
            latest_blob = await conn.fetchrow("""
                SELECT blob, version 
                FROM checkpoint_blobs 
                WHERE thread_id = $1 AND channel = 'messages' 
                ORDER BY version DESC 
                LIMIT 1
            """, thread_id)
            
            if latest_blob and latest_blob['blob']:
                try:
                    # Decode msgpack data
                    decoded_data = msgpack.unpackb(latest_blob['blob'], raw=False)
                    
                    if isinstance(decoded_data, list):
                        print(f"💬 Full Conversation ({len(decoded_data)} messages):")
                        print()
                        
                        for i, item in enumerate(decoded_data, 1):
                            if hasattr(item, 'code') and hasattr(item, 'data'):
                                # This is an ExtType (LangChain message)
                                message = decode_langchain_message(item)
                                
                                if message['type'] == 'HumanMessage':
                                    print(f"👤 User: {message['content']}")
                                elif message['type'] == 'AIMessage':
                                    print(f"🤖 Dr. Sofia: {message['content']}")
                                else:
                                    print(f"❓ {message['type']}: {message['content']}")
                                print("-" * 40)
                    
                    else:
                        print(f"Unexpected data format: {type(decoded_data)}")
                
                except Exception as e:
                    print(f"❌ Error decoding conversation: {e}")
                    print(f"Blob size: {len(latest_blob['blob'])} bytes")
            
            print()
    
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(view_conversations())
