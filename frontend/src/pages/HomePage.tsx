import PredictionForm from "../components/PredictionForm";

export default function HomePage() {
  return (
    <>
      <h1 className="page-title">What's this property worth?</h1>
      <p className="page-subtitle">
        Enter the property details below. The estimate comes from a Linear Regression model
        trained on real listing data.
      </p>
      <PredictionForm />
    </>
  );
}
