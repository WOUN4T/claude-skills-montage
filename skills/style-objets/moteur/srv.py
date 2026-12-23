import http.server,sys,functools
http.server.ThreadingHTTPServer(("127.0.0.1",8733),type("H",(http.server.SimpleHTTPRequestHandler,),{"log_message":lambda *a:None})).serve_forever()
