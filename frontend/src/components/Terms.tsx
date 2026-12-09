/** Terms of service for the MatrixView site and the ContextZeroAI YouTube uploader. */

const UPDATED = "9 December 2026";

export function TermsView() {
  return (
    <article className="privacy md">
      <h1 className="op-name">Terms of service</h1>
      <p className="muted">Last updated {UPDATED}</p>

      <p>
        These terms cover <b>MatrixView</b> (this website) and <b>ContextZeroAI</b>, the tool its author uses to publish
        MatrixView's explainer videos to the{" "}
        <a href="https://www.youtube.com/@contextzeroai" target="_blank" rel="noreferrer">
          ContextZeroAI YouTube channel
        </a>
        . Both are run by Sunil Tiwari.
      </p>

      <h2>Using MatrixView</h2>
      <ul>
        <li>MatrixView is free, educational, and provided as is, without warranties of any kind.</li>
        <li>
          Use the code playground only to learn and experiment. Don't try to break, overload or misuse the service;
          abusive use may be blocked.
        </li>
        <li>
          Lessons and visuals are written to be accurate, but always check important results against the official
          PyTorch and NumPy documentation.
        </li>
      </ul>

      <h2>ContextZeroAI and YouTube API Services</h2>
      <ul>
        <li>
          ContextZeroAI uses YouTube API Services. Its use is subject to the{" "}
          <a href="https://www.youtube.com/t/terms" target="_blank" rel="noreferrer">
            YouTube Terms of Service
          </a>{" "}
          and the{" "}
          <a href="https://policies.google.com/privacy" target="_blank" rel="noreferrer">
            Google Privacy Policy
          </a>
          .
        </li>
        <li>
          It is a private tool that only uploads the author's own original videos to the author's own channel. It is
          not offered to, and cannot be used by, anyone else.
        </li>
        <li>
          How it handles data is described in the{" "}
          <a href="/privacy">privacy policy</a>.
        </li>
      </ul>

      <h2>Changes and contact</h2>
      <p>
        These terms may be updated; the date above shows the latest version. Questions:{" "}
        <a href="mailto:sunil28071987@gmail.com">sunil28071987@gmail.com</a>
      </p>
    </article>
  );
}
