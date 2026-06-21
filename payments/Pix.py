import uuid
import qrcode

class Pix:
    def __init__(self):
        pass

    def create_payment(self):
        # Gerando o ID do pagamento (simulando ID que eu receberia do banco)
        bank_payment_id = str(uuid.uuid4())

        # Gerando a imagem QRCode baseada no ID de pagamento
        img = qrcode.make(bank_payment_id)

        # Salvando a imagem na pasta static/imgs, cada uma possui nome único. O qr_code_payment_ serve como padronização dos dados,
        # ele indica que a imagem se refere a um pagamento Pix.
        img.save(f"static/imgs/qr_code_payment_{bank_payment_id}.png")

        return {"bank_payment_id": bank_payment_id, "qr_code_path": f"qr_code_payment_{bank_payment_id}"}