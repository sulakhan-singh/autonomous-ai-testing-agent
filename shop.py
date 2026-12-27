"""Local, purchase-free shop used by the browser demonstrations."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import json

HTML = r"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Demo Shop</title><style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#f2f5fa;color:#18243b}
header{background:#15233e;color:#fff;padding:22px max(24px,calc((100% - 960px)/2));border-bottom:3px solid #708aff}
h1,h2,h3,p{margin:0}h1{font-size:25px;letter-spacing:-1px}header p{color:#bac9ea;font-size:13px}
main{max-width:1008px;margin:36px auto;padding:0 24px}h2{font-size:27px;letter-spacing:-.8px;margin-bottom:18px}
button,input{font:inherit;padding:10px 14px;border-radius:7px}button{background:#344fbc;color:white;border:0;font-weight:600;cursor:pointer}
input{border:1px solid #aebbd0;background:white;color:#18243b}label{display:inline-flex;align-items:center;gap:10px}
#products{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:22px 0}
article{border:1px solid #d4ddeb;background:white;padding:20px;border-radius:12px;box-shadow:0 3px 12px #2338590a}
article h3{font-size:18px;margin:0 0 22px}article button{font-size:14px}
[hidden]{display:none!important}@media(max-width:650px){#products{grid-template-columns:1fr}main{margin:22px auto}label{display:flex;flex-wrap:wrap}}
</style><header><h1>Demo Shop</h1><p>Local quality engineering environment</p></header><main>
<section id="welcome"><h2>Demo session</h2><p>Enter the local demonstration.</p><button id="enter">Enter shop</button></section>
<section id="inventory" hidden><h2>Inventory</h2><label>Search products <input id="search" type="search"></label><div id="products"></div><button id="cart-button">View cart</button></section>
<section id="cart" hidden><h2>Cart</h2><div id="cart-items"></div><button id="back">Back to inventory</button><button id="checkout">Checkout</button></section>
<section id="checkout-form" hidden><h2>Checkout simulation</h2><form id="order"><label>Name <input id="customer" required></label><button>Place demo order</button></form></section>
<section id="confirmation" hidden><h2>Order confirmed</h2><p>Demo order recorded. No payment was made.</p></section>
<script>
const catalog=[{name:'Canvas Backpack',price:48},{name:'Travel Mug',price:18},{name:'Desk Notebook',price:12}];
const quantities={};const el=id=>document.getElementById(id);
function show(id){['welcome','inventory','cart','checkout-form','confirmation'].forEach(x=>el(x).hidden=x!==id)}
function products(){const q=el('search').value.toLowerCase();el('products').innerHTML='';
catalog.filter(p=>p.name.toLowerCase().includes(q)).forEach(p=>{const a=document.createElement('article');const h=document.createElement('h3');h.textContent=p.name;const b=document.createElement('button');b.textContent='Add to cart';b.onclick=()=>{quantities[p.name]=(quantities[p.name]||0)+1};a.append(h,b);el('products').append(a)})}
function cart(){el('cart-items').innerHTML='';Object.entries(quantities).forEach(([name,qty])=>{const a=document.createElement('article');a.textContent=name+' × '+qty;const b=document.createElement('button');b.textContent='Remove one';b.onclick=()=>{if(--quantities[name]===0)delete quantities[name];cart()};a.append(b);el('cart-items').append(a)});el('checkout').disabled=!Object.keys(quantities).length}
el('enter').onclick=()=>{show('inventory');products()};el('search').oninput=products;
el('cart-button').onclick=()=>{cart();show('cart')};el('back').onclick=()=>show('inventory');
el('checkout').onclick=()=>show('checkout-form');el('order').onsubmit=e=>{e.preventDefault();show('confirmation')};
</script></main></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/products":
            data = json.dumps([{"name":"Canvas Backpack","price":48},
                               {"name":"Travel Mug","price":18},
                               {"name":"Desk Notebook","price":12}]).encode()
            content_type = "application/json"
        else:
            data = HTML.encode("utf-8")
            content_type = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        pass

def start_shop(port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Demo shop: http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()

