from flask import Flask, jsonify, request, send_file, render_template
from datetime import datetime, timedelta

from database import db
from models.Payment import Payment
from payments.Pix import Pix
from flask_socketio import SocketIO

app = Flask(__name__)

app.config["SECRET_KEY"] = "MY_SECRET_KEY"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")


@app.route("/payments/pix", methods=["POST"])
def create_pix_payment():
    response = request.json

    if not response or "amount" not in response:
        return jsonify({"message": "Dados inválidos. Verifique as informações enviadas."}), 400
    
    amount = response.get("amount")

    if not amount:
        return jsonify({"message": "O valor é um campo obrigatório, envie os dados necessários."}), 400

    expiration_date = datetime.now() + timedelta(minutes=30)

    pix_obj = Pix()
    qr_code_data = pix_obj.create_payment()

    payment = Payment(amount=amount, expiration_date=expiration_date, paid=False, bank_payment_id=qr_code_data["bank_payment_id"], qr_code=qr_code_data["qr_code_path"])

    db.session.add(payment)
    db.session.commit()

    return jsonify({"message": "O pagamento foi criado com sucesso.", "payment": payment.to_dict()}), 201

@app.route("/payments/pix/qr_code/<file_name>", methods=["GET"])
def get_image(file_name):
    """
    Rota responsável por enviar a imagem QRCode. O send_file é um método do Flask para enviar arquivos do servidor para o client.
    Podemos enviar imagens e outros tipos de arquivo, como PDF ou CSV.
    """
    return send_file(f"static/imgs/{file_name}.png", mimetype="image/png")

@app.route("/payments/pix/confirmation", methods=["POST"])
def pix_confirmation():
    response = request.json
    bank_payment_id = response.get("bank_payment_id")
    amount = response.get("amount")

    if not response:
        return jsonify({"message": "Dados de pagamento incorretos!"}), 400

    payment = Payment.query.filter_by(bank_payment_id=bank_payment_id).first()

    if amount != payment.amount:
        return jsonify({"message": "Dados de pagamento incorretos."}), 400

    if not payment or payment.paid:
        return jsonify({"message": "Pagamento não encontrado!"}), 404

    payment.paid = True

    db.session.commit()

    socketio.emit(f"payment-confirmation-{payment.id}")

    return jsonify({"message": "O pagamento foi confirmado com sucesso."})

@app.route("/payments/pix/<int:id>", methods=["GET"])
def get_pix_payment(id):
    payment = Payment.query.get(id)

    if not payment:
        return render_template('404.html')

    if payment.paid:
        return render_template('confirmed_payment.html', amount=payment.amount, id=payment.id)

    return render_template('payment.html', id=payment.id, amount=payment.amount, qr_code=payment.qr_code, host="http://127.0.0.1:5000")

@socketio.on("connect")
def handle_connection():
    print("Client connected on the server.")

@socketio.on("disconnect")
def handle_disconnection():
    print("Client disconnected from the server.")


if __name__ == "__main__":
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)