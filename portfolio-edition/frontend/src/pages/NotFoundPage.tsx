import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <div className="panel not-found">
      <h1 className="page-title" style={{ fontSize: 32 }}>
        Page not found
      </h1>
      <p className="page-subtitle" style={{ margin: "0 auto 24px" }}>
        That page doesn't exist.
      </p>
      <Link to="/">
        <button className="primary" type="button">
          Back to the estimator
        </button>
      </Link>
    </div>
  );
}
