import { Link } from "react-router-dom";

export function Landing() {
  return (
    <div>
      <section className="mx-auto max-w-4xl px-4 py-20 text-center">
        <h1 className="text-4xl font-extrabold tracking-tight text-gray-900 sm:text-5xl">
          Report. Track. Improve Your City.
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-gray-600">
          AI-powered civic issue reporting that turns citizen complaints into accountable action.
        </p>
        <div className="mt-8 flex justify-center gap-4">
          <Link
            to="/report"
            className="rounded-md bg-civic-600 px-6 py-3 font-semibold text-white hover:bg-civic-700"
          >
            Report an Issue
          </Link>
          <Link
            to="/public-dashboard"
            className="rounded-md border border-gray-300 px-6 py-3 font-semibold text-gray-700 hover:bg-gray-50"
          >
            Explore Public Dashboard
          </Link>
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-4 pb-20">
        <div className="grid grid-cols-1 gap-4 text-center sm:grid-cols-5">
          {["Report", "AI Triage", "Department", "Resolution", "Verification"].map((step, index) => (
            <div key={step} className="rounded-lg border border-gray-200 bg-white p-4">
              <div className="mx-auto mb-2 flex h-8 w-8 items-center justify-center rounded-full bg-civic-100 text-sm font-bold text-civic-700">
                {index + 1}
              </div>
              <p className="text-sm font-medium text-gray-700">{step}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
