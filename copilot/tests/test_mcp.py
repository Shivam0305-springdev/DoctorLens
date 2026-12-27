from app.mcp_server import handle, TOOLS
def test_list(): assert len(handle({"id":1,"method":"tools/list"})["result"]["tools"])>=7
def test_call():
 r=handle({"id":2,"method":"tools/call","params":{"name":"queue_describe","arguments":{}}})
 assert not r["result"]["isError"] and "orders.retry" in r["result"]["content"][0]["text"]
def test_init(): assert handle({"id":3,"method":"initialize","params":{}})["result"]["serverInfo"]["name"]=="doctorops"
