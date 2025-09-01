# Stripe FAstapi

from fastapi import FastAPI, Request, HTTPException
import stripe, os

app = FastAPI()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

# 1. Créer un PaymentIntent
@app.post("/create-payment-intent")
async def create_payment_intent():
    try:
        intent = stripe.PaymentIntent.create(
            amount=2000,  # en centimes => 20,00 €
            currency="eur",
            automatic_payment_methods={"enabled": True}
        )
        return {"clientSecret": intent.client_secret}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 2. Webhook Stripe
@app.post("/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Gestion des événements
    if event["type"] == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        print(f"✅ Paiement réussi {payment_intent['id']}")
        # TODO : mise à jour BDD, envoi email, etc.

    elif event["type"] == "invoice.payment_failed":
        invoice = event["data"]["object"]
        print(f"❌ Paiement d’abonnement échoué {invoice['id']}")

    return {"status": "success"}
