# Arabic Academic AI Document Formatter

Application web complète pour transformer un texte arabe brut en document académique professionnel avec aperçu HTML, PDF et Word.

## Fonctionnalités

- Coller un texte en arabe dans une interface web RTL.
- Analyse par l'API OpenAI / ChatGPT.
- Correction linguistique, suppression des symboles inutiles, détection de titres/sous-titres.
- Restructuration académique avec table des matières.
- Génération PDF avec pagination, titres colorés, RTL et police arabe professionnelle.
- Génération DOCX téléchargeable.
- Déploiement prêt pour Render + Vercel.

## Architecture

```text
arabic-academic-ai-app/
  backend/   FastAPI + OpenAI + WeasyPrint + python-docx
  frontend/  Next.js + React + TypeScript
```

## Lancement local

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Remplir OPENAI_API_KEY dans .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Le backend sera accessible sur `http://localhost:8000`.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Le frontend sera accessible sur `http://localhost:3000`.

## Déploiement Render + Vercel

### Backend sur Render

1. Pousser ce dossier sur GitHub.
2. Sur Render, créer un nouveau Web Service depuis le repo GitHub.
3. Choisir `Docker` comme environnement.
4. Root Directory : `backend`.
5. Ajouter les variables d'environnement :

```text
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1-mini
BACKEND_CORS_ORIGINS=https://VOTRE-PROJET.vercel.app
FILE_TTL_SECONDS=3600
```

6. Après déploiement, Render fournit une URL du type :

```text
https://arabic-ai-doc-backend.onrender.com
```

### Frontend sur Vercel

1. Importer le même repo dans Vercel.
2. Root Directory : `frontend`.
3. Ajouter la variable d'environnement :

```text
NEXT_PUBLIC_API_BASE_URL=https://arabic-ai-doc-backend.onrender.com
```

4. Déployer. Vercel fournit une URL publique du type :

```text
https://arabic-academic-ai-app.vercel.app
```

5. Mettre à jour `BACKEND_CORS_ORIGINS` dans Render avec l'URL Vercel finale, puis redéployer le backend.

## Notes importantes

- Sans `OPENAI_API_KEY`, le backend utilise un mode de secours local très simple pour le développement, mais la correction IA complète nécessite l'API OpenAI.
- Les fichiers générés sont stockés en mémoire pendant `FILE_TTL_SECONDS`, puis expirent automatiquement.
- Pour la production à fort trafic, remplacer le stockage mémoire par S3, Cloudflare R2 ou un bucket compatible.
