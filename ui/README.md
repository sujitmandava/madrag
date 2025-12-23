# Madrag UI

A React frontend for the Madrag RAG system.

## Getting Started

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm run dev
```

3. The app will be available at `http://localhost:3000`

## Features

- Clean, modern UI with Tailwind CSS
- Domain selection (Global Development, Healthcare)
- Real-time query processing
- Loading states and error handling
- Responsive design

## API Integration

The frontend connects to the FastAPI backend running on `http://localhost:8000` via a proxy configured in `vite.config.ts`.
