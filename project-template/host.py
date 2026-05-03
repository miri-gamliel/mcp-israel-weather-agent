# import asyncio
# from contextlib import AsyncExitStack
# from typing import Any

# import httpx

# from anthropic import Anthropic
# from client import MCPClient
# from dotenv import load_dotenv

# load_dotenv()


# class ChatHost:
#     def __init__(self):
#         self.mcp_clients: list[MCPClient] = [MCPClient("./weather_USA.py")]
#         self.tool_clients: dict[str, tuple[MCPClient, str]] = {}
#         self.clients_connected = False
#         self.exit_stack = AsyncExitStack()
#         # self.anthropic = Anthropic()
#         # For Netfree
#         transport = httpx.HTTPTransport(verify=False)
#         self.anthropic = Anthropic(http_client=httpx.Client(transport=transport))

#     async def connect_mcp_clients(self):
#         """Connect all configured MCP clients once."""
#         if self.clients_connected:
#             return

#         for client in self.mcp_clients:
#             if client.session is None:
#                 await client.connect_to_server()

#         if not self.mcp_clients:
#             raise RuntimeError("No MCP clients are connected")

#         self.clients_connected = True

#     async def get_available_tools(self) -> list[dict[str, Any]]:
#         """Collect tools from all MCP clients and map them back to their owner."""
#         await self.connect_mcp_clients()
#         self.tool_clients = {}
#         available_tools: list[dict[str, Any]] = []

#         for client in self.mcp_clients:
#             if client.session is None:
#                 print(f"Warning: MCP client {client.client_name} is not connected, skipping")
#                 continue

#             try:
#                 response = await client.session.list_tools()
#                 for tool in response.tools:
#                     exposed_name = f"{client.client_name}__{tool.name}"
#                     if exposed_name in self.tool_clients:
#                         raise RuntimeError(f"Duplicate tool name detected: {exposed_name}")

#                     self.tool_clients[exposed_name] = (client, tool.name)
#                     available_tools.append(
#                         {
#                             "name": exposed_name,
#                             "description": f"[{client.client_name}] {tool.description}",
#                             "input_schema": tool.inputSchema,
#                         }
#                     )
#             except Exception as e:
#                 print(f"Warning: Failed to get tools from {client.client_name}: {str(e)}")
#                 continue

#         if not available_tools:
#             raise RuntimeError("No tools available from any MCP client")

#         return available_tools


#     async def process_query(self, query: str) -> str:
#         """Process a query using Claude and available tools"""
#         messages = [{"role": "user", "content": query}]
#         available_tools = await self.get_available_tools()
#         final_text = []

#         while True:
#             response = self.anthropic.messages.create(
#                 model="claude-haiku-4-5",
#                 max_tokens=1000,
#                 messages=messages,
#                 tools=available_tools
#             )

#             assistant_message_content = []
#             tool_results = []
#             saw_tool_use = False

#             for content in response.content:
#                 assistant_message_content.append(content)

#                 if content.type == 'text':
#                     final_text.append(content.text)
#                     continue

#                 if content.type != 'tool_use':
#                     continue

#                 saw_tool_use = True
#                 tool_name = content.name
#                 tool_args = content.input

#                 if tool_name not in self.tool_clients:
#                     raise RuntimeError(f"Unknown tool requested by model: {tool_name}")

#                 client, original_tool_name = self.tool_clients[tool_name]
#                 if client.session is None:
#                     raise RuntimeError(f"MCP client {client.client_name} is not connected")

#                 result = await client.session.call_tool(original_tool_name, tool_args)
#                 final_text.append(f"[Calling tool {tool_name} with args {tool_args}]")
#                 tool_results.append(
#                     {
#                         "type": "tool_result",
#                         "tool_use_id": content.id,
#                         "content": result.content,
#                     }
#                 )

#             messages.append({
#                 "role": "assistant",
#                 "content": assistant_message_content
#             })

#             if not saw_tool_use:
#                 break

#             messages.append({
#                 "role": "user",
#                 "content": tool_results
#             })

#         return "\n".join(final_text)
    
#     async def chat_loop(self):
#         """Run an interactive chat loop"""
#         print("\nMCP Client Started!")
#         print("Type your queries or 'quit' to exit.")
        
#         while True:
#             try:
#                 query = input("\nQuery: ").strip()
                
#                 if query.lower() == 'quit':
#                     break
                
#                 response = await self.process_query(query)
#                 print("\n" + response)
                
#             except Exception as e:
#                 print(f"\nchat_loop Error: {str(e)}")
                
#     async def cleanup(self):
#         """Clean up resources"""
#         for client in reversed(self.mcp_clients):
#             await client.cleanup()
#         await self.exit_stack.aclose()
        
        
# async def main():
#     host = ChatHost()
#     try:
#         await host.chat_loop()
#     finally:
#         await host.cleanup()
        
# if __name__ == "__main__":
#     asyncio.run(main())


import asyncio
from contextlib import AsyncExitStack
from typing import Any

import httpx
from openai import OpenAI  # שינוי מ-Anthropic
from client import MCPClient
from dotenv import load_dotenv

load_dotenv()

class ChatHost:
    def __init__(self):
        self.mcp_clients: list[MCPClient] = [MCPClient("./weather_USA.py"), MCPClient("./weather_Israel.py")]
        self.tool_clients: dict[str, tuple[MCPClient, str]] = {}
        self.clients_connected = False
        self.exit_stack = AsyncExitStack()
        
        # הגדרות OpenAI מותאמות לנטפרי (ביטול אימות SSL אם נדרש)
        transport = httpx.HTTPTransport(verify=False)
        self.openai_client = OpenAI(
            http_client=httpx.Client(transport=transport),
        )

    async def connect_mcp_clients(self):
        """Connect all configured MCP clients once."""
        if self.clients_connected:
            return

        for client in self.mcp_clients:
            if client.session is None:
                await client.connect_to_server()

        if not self.mcp_clients:
            raise RuntimeError("No MCP clients are connected")

        self.clients_connected = True

    async def get_available_tools(self) -> list[dict[str, Any]]:
        """Collect tools and format them for OpenAI tool calling."""
        await self.connect_mcp_clients()
        self.tool_clients = {}
        openai_tools: list[dict[str, Any]] = []

        for client in self.mcp_clients:
            if client.session is None:
                continue

            try:
                response = await client.session.list_tools()
                for tool in response.tools:
                    exposed_name = f"{client.client_name}__{tool.name}"
                    self.tool_clients[exposed_name] = (client, tool.name)
                    
                    # התאמת המבנה לפורמט של OpenAI
                    openai_tools.append({
                        "type": "function",
                        "function": {
                            "name": exposed_name,
                            "description": f"[{client.client_name}] {tool.description}",
                            "parameters": tool.inputSchema,
                        }
                    })
            except Exception as e:
                print(f"Warning: Failed to get tools from {client.client_name}: {str(e)}")

        return openai_tools

    async def process_query(self, query: str) -> str:
        """Process query using OpenAI and MCP tools"""
        messages = [{"role": "user", "content": query}]
        available_tools = await self.get_available_tools()
        final_text = []

        while True:
            # קריאה ל-OpenAI
            response = self.openai_client.chat.completions.create(
                model="gpt-4o", # או gpt-3.5-turbo
                messages=messages,
                tools=available_tools if available_tools else None,
                tool_choice="auto" if available_tools else None
            )

            response_message = response.choices[0].message
            messages.append(response_message)

            if response_message.content:
                final_text.append(response_message.content)

            # בדיקה אם המודל ביקש להפעיל כלים
            if not response_message.tool_calls:
                break

            for tool_call in response_message.tool_calls:
                tool_name = tool_call.function.name
                import json
                tool_args = json.loads(tool_call.function.arguments)

                if tool_name not in self.tool_clients:
                    continue

                client, original_tool_name = self.tool_clients[tool_name]
                
                # ביצוע הקריאה לכלי דרך ה-MCP Server
                result = await client.session.call_tool(original_tool_name, tool_args)
                
                final_text.append(f"[Calling tool {tool_name}]")
                
                # הוספת תוצאת הכלי להיסטוריית ההודעות
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": str(result.content),
                })

        return "\n".join([t for t in final_text if t])

    async def chat_loop(self):
        print("\nMCP Host (OpenAI) Started!")
        while True:
            try:
                query = input("\nQuery: ").strip()
                if query.lower() in ['quit', 'exit']: break
                response = await self.process_query(query)
                print("\n" + response)
            except Exception as e:
                print(f"\nError: {str(e)}")

    async def cleanup(self):
        for client in reversed(self.mcp_clients):
            await client.cleanup()
        await self.exit_stack.aclose()

async def main():
    host = ChatHost()
    try:
        await host.chat_loop()
    finally:
        await host.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
