/** Privacy policy for the MatrixView site and the ContextZeroAI YouTube uploader. */

const UPDATED = "14 December 2026";

export function PrivacyView() {
  return (
    <article className="privacy md">
      <h1 className="op-name">Privacy policy</h1>
      <p className="muted">Last updated {UPDATED}</p>

      <p>
        This policy covers <b>MatrixView</b> (this website) and <b>ContextZeroAI</b>, a small tool its author uses to
        publish MatrixView's explainer videos to the author's own YouTube channel. Both are run by Sunil Tiwari.
      </p>

      <h2>The MatrixView website</h2>
      <ul>
        <li>There are no accounts, no sign-in, no ads and no cookies.</li>
        <li>
          To see how many people use the site, each page view sends an anonymous count to the MatrixView server: the
          page's address, the site that linked you here (just its name, e.g. youtube.com), whether you played a Short
          or ran the playground, and a random id stored in your browser so repeat visits aren't double-counted. No IP
          address, name or other personal data is stored with it, and it isn't shared with anyone. Clearing your
          browser data resets the id.
        </li>
        <li>
          Your progress (quiz scores, flash-card schedule, layout preferences, playground drafts) is saved only in your
          own browser's storage. It never leaves your device, and clearing your browser data removes it.
        </li>
        <li>
          Code you run in the code playground, and the settings you pick in the visualizers, are sent to the MatrixView
          server only to compute the result. They are not stored or linked to you.
        </li>
        <li>
          The site is hosted on Vercel and the server on Railway; like any web host they may keep standard request logs
          (such as IP address and time) for security and operations.
        </li>
      </ul>

      <h2>ContextZeroAI (YouTube uploader)</h2>
      <p>
        ContextZeroAI uses <b>YouTube API Services</b>. By using it you agree to be bound by the{" "}
        <a href="https://www.youtube.com/t/terms" target="_blank" rel="noreferrer">
          YouTube Terms of Service
        </a>
        , and Google's handling of data is described in the{" "}
        <a href="https://policies.google.com/privacy" target="_blank" rel="noreferrer">
          Google Privacy Policy
        </a>
        .
      </p>
      <ul>
        <li>
          It is a private, single-user tool. It only accesses the author's own YouTube channel and is not offered to
          anyone else.
        </li>
        <li>
          It uploads the author's own videos (with title, description, tags and a scheduled publish time) and reads the
          signed-in channel's name to make sure uploads go to the right channel. It does not read, collect or store data
          about any other user or channel.
        </li>
        <li>
          It keeps only the ID and scheduled time of each uploaded video, and the sign-in token, in local files on the
          author's computer. Nothing is shared with or sold to anyone.
        </li>
        <li>
          Access can be revoked at any time in{" "}
          <a href="https://security.google.com/settings/security/permissions" target="_blank" rel="noreferrer">
            Google security settings
          </a>
          ; the local files can be deleted at any time.
        </li>
        <li>Videos use AI-generated narration, which is disclosed on every upload.</li>
      </ul>

      <h2>Contact</h2>
      <p>
        Questions about this policy: <a href="mailto:sunil28071987@gmail.com">sunil28071987@gmail.com</a>
      </p>
    </article>
  );
}
