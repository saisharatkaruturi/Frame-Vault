import Link from "next/link";

export default function NotFound() {
  return (
    <main className="centered">
      <div className="card auth-card">
        <h1>Page not found</h1>
        <p className="muted">The page you asked for does not exist.</p>
        <Link className="btn" href="/projects">Go to your projects</Link>
      </div>
    </main>
  );
}
