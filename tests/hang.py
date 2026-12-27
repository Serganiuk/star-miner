import sys,threading,time
import grpc
from concurrent import futures
if sys.argv[1]=='srv':
    def h(r,c):
        while True: yield b'x'; time.sleep(.2)
    class H(grpc.GenericRpcHandler):
        def service(self,d): return grpc.unary_stream_rpc_method_handler(h)
    s=grpc.server(futures.ThreadPoolExecutor(4),handlers=(H(),));s.add_insecure_port('127.0.0.1:29421');s.start();time.sleep(90)
else:
    from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
    srv=ThreadingHTTPServer(('127.0.0.1',28787),SimpleHTTPRequestHandler);threading.Thread(target=srv.serve_forever,daemon=True).start()
    n=[0]
    def t():
        with grpc.insecure_channel('127.0.0.1:29421') as ch:
            for m in ch.unary_stream('/a/b')(b''): n[0]+=1
    threading.Thread(target=t,daemon=True).start();time.sleep(3);print('messages',n[0],'main ends',flush=True)
