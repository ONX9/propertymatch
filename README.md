# PropertyMatch

A portfolio demo that matches plain-language property requests to listings and captures buyer interest for sellers.

## Run locally

Start the API:

```bash
cd /home/droxar/PropertyMatch
.venv/bin/pip install -r Backend/requirements.txt
.venv/bin/uvicorn Backend.main:app --reload
```

In a second terminal, start the frontend:

```bash
cd /home/droxar/PropertyMatch/frontend
npm install
npm run dev
```

## Deploy a public demo

The frontend and API deploy independently.

1. Create a private or public GitHub repository and push this project. Do not include `Backend/.env` or `Backend/inquiries.json`.
2. In Render, create a Blueprint from the repository. It reads `render.yaml` and deploys the FastAPI service.
3. In Render's environment settings, set `SELLER_NOTIFICATION_EMAIL`, SMTP credentials, and `ALLOWED_ORIGINS` after the frontend is live.
4. In Vercel, import the same repository, set the project root directory to `frontend`, and deploy.
5. In Vercel, set `VITE_API_URL` to the Render API URL, for example `https://propertymatch-api.onrender.com`, and redeploy.
6. Set Render's `ALLOWED_ORIGINS` to the Vercel frontend URL, for example `https://propertymatch.vercel.app`, then redeploy the API.

The live app uses a JSON file for inquiries, so treat this as a demo. Use a database before accepting real customer data.
