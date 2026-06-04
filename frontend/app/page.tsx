'use client';

import { FormEvent, useMemo, useState } from 'react';

type ProcessResponse = {
  job_id: string;
  title: string;
  html: string;
  pdf_url: string;
  docx_url: string;
};

const SAMPLE_ARABIC_TEXT = `## أثر القراءة في بناء المعرفة

**تعد القراءة من أهم الوسائل التي تساعد الإنسان على تنمية فكره وتوسيع مداركه.** فهي تفتح أمامه آفاقا جديدة، وتمنحه القدرة على فهم العالم من حوله.

---
فوائد القراءة

تساعد القراءة على تحسين اللغة، وتقوية الذاكرة، وتنمية القدرة على التحليل والنقد. كما أنها تسهم في بناء شخصية متوازنة قادرة على الحوار والإبداع.

الخاتمة

إن الاهتمام بالقراءة ليس ترفا ثقافيا، بل هو ضرورة علمية وحضارية.`;

export default function HomePage() {
  const [text, setText] = useState(SAMPLE_ARABIC_TEXT);
  const [result, setResult] = useState<ProcessResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const apiBaseUrl = useMemo(() => {
    return (process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setResult(null);

    if (text.trim().length < 3) {
      setError('Veuillez coller un texte arabe plus long.');
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch(`${apiBaseUrl}/api/process`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });

      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(body?.detail || 'Erreur lors du traitement du document.');
      }

      const data = (await response.json()) as ProcessResponse;
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erreur inconnue.');
    } finally {
      setIsLoading(false);
    }
  }

  const pdfUrl = result ? `${apiBaseUrl}${result.pdf_url}` : '#';
  const docxUrl = result ? `${apiBaseUrl}${result.docx_url}` : '#';

  return (
    <main className="page-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">IA + mise en page académique arabe</p>
          <h1>Transformez un texte arabe brut en PDF professionnel</h1>
          <p className="hero-copy">
            Collez votre texte, laissez l'IA corriger et structurer le contenu, puis téléchargez un PDF paginé et une version Word.
          </p>
        </div>
      </section>

      <section className="workspace">
        <form className="card input-card" onSubmit={handleSubmit}>
          <div className="card-header">
            <div>
              <h2>Texte source</h2>
              <p>Le texte est interprété en arabe et restitué en mise en page RTL.</p>
            </div>
            <button type="submit" disabled={isLoading}>
              {isLoading ? 'Traitement...' : 'Générer'}
            </button>
          </div>

          <textarea
            dir="rtl"
            lang="ar"
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="الصق النص العربي هنا..."
          />

          {error && <div className="error-box">{error}</div>}
        </form>

        <section className="card preview-card">
          <div className="card-header preview-header">
            <div>
              <h2>Aperçu</h2>
              <p>{result ? result.title : 'Le résultat apparaîtra ici après génération.'}</p>
            </div>
            <div className="actions">
              <a className={!result ? 'disabled' : ''} href={pdfUrl} aria-disabled={!result}>
                PDF
              </a>
              <a className={!result ? 'disabled' : ''} href={docxUrl} aria-disabled={!result}>
                Word
              </a>
            </div>
          </div>

          <div className="preview-frame-wrap">
            {result ? (
              <iframe title="Aperçu du document" srcDoc={result.html} className="preview-frame" />
            ) : (
              <div className="empty-preview">
                <span>معاينة المستند</span>
                <p>La prévisualisation HTML sera affichée après l'analyse IA.</p>
              </div>
            )}
          </div>
        </section>
      </section>
    </main>
  );
}
