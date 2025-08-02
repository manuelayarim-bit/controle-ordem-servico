
from flask import Flask, render_template, request, redirect, url_for, jsonify
from database import init_db, add_seller, get_sellers, add_order, update_order, get_orders
import uuid

app = Flask(__name__)

# Inicializar banco de dados
init_db()

# Configuração de status e localizações
STATUS_OPTIONS = [
    'Ainda não pedido', 'Já pedido / Aguardando lente', 'Barrado para análise',
    'Mesa da Vanessa', 'Produção no laboratório', 'Outra loja', 'Coloração', 'Pronto'
]
LOCATION_OPTIONS = [
    'Gaveta Zeiss', 'Gaveta Essilor', 'Gaveta Outros', 'Gaveta Assistência', 'Vanessa', 'Laboratório'
]
STATUS_STYLES = {
    'Ainda não pedido': 'bg-gray-300',
    'Já pedido / Aguardando lente': 'bg-yellow-300',
    'Barrado para análise': 'bg-red-300',
    'Mesa da Vanessa': 'bg-purple-300',
    'Produção no laboratório': 'bg-blue-300',
    'Outra loja': 'bg-orange-300',
    'Coloração': 'bg-pink-300',
    'Pronto': 'bg-green-300'
}

@app.route('/')
def index():
    search_term = request.args.get('search', '')
    seller_id = request.args.get('seller', '')
    status = request.args.get('status', '')
    location = request.args.get('location', '')
    
    orders = get_orders(search_term, seller_id, status, location)
    sellers = get_sellers()
    
    active_orders = [o for o in orders if o[6] != 'Pronto']
    finished_orders = [o for o in orders if o[6] == 'Pronto']
    
    return render_template('index.html', active_orders=active_orders, finished_orders=finished_orders,
                           sellers=sellers, status_options=STATUS_OPTIONS, location_options=LOCATION_OPTIONS,
                           status_styles=STATUS_STYLES, search_term=search_term, selected_seller=seller_id,
                           selected_status=status, selected_location=location)

@app.route('/add_order', methods=['GET', 'POST'])
def add_order_route():
    if request.method == 'POST':
        order = {
            'id': str(uuid.uuid4())[:8],  # ID único curto
            'client_name': request.form['client_name'],
            'sale_date': request.form['sale_date'],
            'expected_date': request.form['expected_date'],
            'delivery_date': request.form['delivery_date'],
            'seller_id': request.form['seller_id'],
            'status': request.form['status'],
            'location': request.form['location']
        }
        add_order(order)
        return redirect(url_for('index'))
    
    sellers = get_sellers()
    return render_template('add_order.html', sellers=sellers, status_options=STATUS_OPTIONS,
                           location_options=LOCATION_OPTIONS)

@app.route('/add_seller', methods=['GET', 'POST'])
def add_seller_route():
    if request.method == 'POST':
        name = request.form['name']
        if add_seller(name):
            return redirect(url_for('index'))
        else:
            return render_template('add_seller.html', error="Vendedor já existe")
    return render_template('add_seller.html')

@app.route('/update_order/<order_id>', methods=['POST'])
def update_order_route(order_id):
    field = request.form['field']
    value = request.form['value']
    update_order(order_id, field, value)
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    app.run(debug=True)
