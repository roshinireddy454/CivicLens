import { zodResolver } from "@hookform/resolvers/zod";
import { useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { useNavigate } from "react-router-dom";
import { z } from "zod";

import { analyzeImage } from "../services/aiService";
import { createIssue } from "../services/issueService";
import type { AIAnalysis } from "../types/ai";
import { ISSUE_CATEGORIES, type DuplicateWarning } from "../types/issue";

const reportSchema = z.object({
  title: z.string().min(3, "Title must be at least 3 characters."),
  description: z.string().min(10, "Please describe the issue in at least 10 characters."),
  category: z.enum([
    "POTHOLE",
    "ROAD_DAMAGE",
    "BROKEN_STREETLIGHT",
    "GARBAGE",
    "OVERFLOWING_BIN",
    "WATER_LEAK",
    "BLOCKED_DRAIN",
    "DAMAGED_PUBLIC_INFRASTRUCTURE",
    "OTHER",
  ]),
});

type ReportFormValues = z.infer<typeof reportSchema>;

type LocationState = {
  latitude: number;
  longitude: number;
  address: string;
} | null;

export function Report() {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [location, setLocation] = useState<LocationState>(null);
  const [locationError, setLocationError] = useState<string | null>(null);
  const [isLocating, setIsLocating] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [aiAnalysis, setAiAnalysis] = useState<AIAnalysis | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [aiError, setAiError] = useState<string | null>(null);
  const [duplicateWarning, setDuplicateWarning] = useState<DuplicateWarning | null>(null);
  const [pendingValues, setPendingValues] = useState<ReportFormValues | null>(null);
  const [isResubmitting, setIsResubmitting] = useState(false);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<ReportFormValues>({
    resolver: zodResolver(reportSchema),
    defaultValues: { category: "POTHOLE" },
  });

  const handleImageChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setImageFile(file);
    setImagePreview(URL.createObjectURL(file));
    setAiAnalysis(null);
    setAiError(null);
    setIsAnalyzing(true);

    try {
      const analysis = await analyzeImage(file, "");
      setAiAnalysis(analysis);
      setValue("category", analysis.category);
    } catch {
      setAiError("AI analysis is unavailable right now — your report will be queued for manual review.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleCaptureLocation = () => {
    if (!navigator.geolocation) {
      setLocationError("Geolocation is not supported by your browser.");
      return;
    }

    setIsLocating(true);
    setLocationError(null);

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        let address = "";

        try {
          const response = await fetch(
            `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${latitude}&lon=${longitude}`
          );
          if (response.ok) {
            const data = await response.json();
            address = data.display_name ?? "";
          }
        } catch {
          // Reverse geocoding is best-effort; leave address blank if it fails.
        }

        setLocation({ latitude, longitude, address });
        setIsLocating(false);
      },
      (error) => {
        setLocationError(
          error.code === error.PERMISSION_DENIED
            ? "Location permission denied. Please allow location access to continue."
            : "Could not determine your location. Please try again."
        );
        setIsLocating(false);
      }
    );
  };

  const onSubmit = async (values: ReportFormValues) => {
    setSubmitError(null);
    setDuplicateWarning(null);

    if (!imageFile) {
      setSubmitError("Please attach a photo of the issue.");
      return;
    }
    if (!location) {
      setSubmitError("Please capture your location before submitting.");
      return;
    }

    try {
      const issue = await createIssue({
        title: values.title,
        description: values.description,
        category: values.category,
        latitude: location.latitude,
        longitude: location.longitude,
        address: location.address || undefined,
        image: imageFile,
      });
      navigate(`/issues/${issue.id}`);
    } catch (err: any) {
      const error = err?.response?.data?.error;
      if (err?.response?.status === 409 && error?.code === "POSSIBLE_DUPLICATE") {
        setDuplicateWarning(error.duplicate);
        setPendingValues(values);
        return;
      }
      setSubmitError(error?.message ?? "Failed to submit report. Please try again.");
    }
  };

  const handleSubmitAnyway = async () => {
    if (!pendingValues || !imageFile || !location || !duplicateWarning) return;

    setIsResubmitting(true);
    setSubmitError(null);

    try {
      const issue = await createIssue({
        title: pendingValues.title,
        description: pendingValues.description,
        category: pendingValues.category,
        latitude: location.latitude,
        longitude: location.longitude,
        address: location.address || undefined,
        image: imageFile,
        duplicateOf: duplicateWarning.duplicate_issue_id,
      });
      navigate(`/issues/${issue.id}`);
    } catch (err: any) {
      setSubmitError(err?.response?.data?.error?.message ?? "Failed to submit report. Please try again.");
    } finally {
      setIsResubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Report a Civic Issue</h1>
      <p className="mt-1 text-sm text-gray-500">
        Add a photo, confirm your location, and describe the problem.
      </p>

      <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-6" noValidate>
        <div>
          <label className="block text-sm font-medium text-gray-700">Photo</label>
          <div
            onClick={() => fileInputRef.current?.click()}
            className="mt-1 flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-gray-300 p-6 hover:border-civic-400"
          >
            {imagePreview ? (
              <img src={imagePreview} alt="Preview" className="h-40 w-full rounded-md object-cover" />
            ) : (
              <p className="text-sm text-gray-500">Tap to take or upload a photo</p>
            )}
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            capture="environment"
            onChange={handleImageChange}
            className="hidden"
          />

          {isAnalyzing && <p className="mt-2 text-sm text-gray-500">Analyzing photo...</p>}

          {aiAnalysis && (
            <div className="mt-3 rounded-lg bg-blue-50 p-4 text-sm">
              <p className="font-semibold text-blue-900">
                Detected Issue: {aiAnalysis.category.replaceAll("_", " ")}
              </p>
              <p className="mt-1 text-blue-800">
                Severity: <span className="font-medium">{aiAnalysis.severity}</span> &middot; AI Confidence:{" "}
                <span className="font-medium">{Math.round(aiAnalysis.confidence * 100)}%</span>
              </p>
              <p className="mt-1 text-blue-800">{aiAnalysis.summary}</p>
              {aiAnalysis.needs_review && (
                <p className="mt-2 font-medium text-amber-700">
                  Confidence is low — this report will be queued for human review. Please double-check the
                  category below.
                </p>
              )}
            </div>
          )}

          {aiError && (
            <p role="alert" className="mt-2 text-sm text-amber-700">
              {aiError}
            </p>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700">Location</label>
          <button
            type="button"
            onClick={handleCaptureLocation}
            disabled={isLocating}
            className="mt-1 w-full rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            {isLocating ? "Detecting location..." : location ? "Location captured — tap to refresh" : "Use My Location"}
          </button>
          {location && (
            <p className="mt-2 text-xs text-gray-500">
              {location.address || `${location.latitude.toFixed(5)}, ${location.longitude.toFixed(5)}`}
            </p>
          )}
          {locationError && (
            <p role="alert" className="mt-2 text-sm text-red-600">
              {locationError}
            </p>
          )}
        </div>

        <div>
          <label htmlFor="category" className="block text-sm font-medium text-gray-700">
            Category
          </label>
          <select
            id="category"
            {...register("category")}
            className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 focus:border-civic-500 focus:outline-none focus:ring-1 focus:ring-civic-500"
          >
            {ISSUE_CATEGORIES.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="title" className="block text-sm font-medium text-gray-700">
            Title
          </label>
          <input
            id="title"
            type="text"
            {...register("title")}
            placeholder="e.g. Large pothole on Main Street"
            className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 focus:border-civic-500 focus:outline-none focus:ring-1 focus:ring-civic-500"
          />
          {errors.title && (
            <p role="alert" className="mt-1 text-sm text-red-600">
              {errors.title.message}
            </p>
          )}
        </div>

        <div>
          <label htmlFor="description" className="block text-sm font-medium text-gray-700">
            Description
          </label>
          <textarea
            id="description"
            rows={4}
            {...register("description")}
            placeholder="Describe what you see and why it matters."
            className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 focus:border-civic-500 focus:outline-none focus:ring-1 focus:ring-civic-500"
          />
          {errors.description && (
            <p role="alert" className="mt-1 text-sm text-red-600">
              {errors.description.message}
            </p>
          )}
        </div>

        {duplicateWarning && (
          <div className="rounded-lg border border-amber-300 bg-amber-50 p-4">
            <p className="font-semibold text-amber-900">A similar issue has already been reported nearby</p>
            <div className="mt-3 flex gap-3">
              <img
                src={duplicateWarning.image_url}
                alt={duplicateWarning.title}
                className="h-16 w-16 flex-shrink-0 rounded-md object-cover"
              />
              <div>
                <p className="text-sm font-medium text-gray-900">{duplicateWarning.title}</p>
                <p className="font-mono text-xs text-gray-500">{duplicateWarning.reference_code}</p>
              </div>
            </div>
            <p className="mt-2 text-sm text-amber-800">{duplicateWarning.message}</p>
            <div className="mt-3 flex flex-col gap-2 sm:flex-row">
              <button
                type="button"
                onClick={() => navigate(`/issues/${duplicateWarning.duplicate_issue_id}`)}
                className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
              >
                View Existing Issue
              </button>
              <button
                type="button"
                onClick={handleSubmitAnyway}
                disabled={isResubmitting}
                className="flex-1 rounded-md bg-civic-600 px-3 py-2 text-sm font-medium text-white hover:bg-civic-700 disabled:opacity-50"
              >
                {isResubmitting ? "Submitting..." : "Submit as Additional Report"}
              </button>
            </div>
          </div>
        )}

        {submitError && (
          <p role="alert" className="text-sm text-red-600">
            {submitError}
          </p>
        )}

        <button
          type="submit"
          disabled={isSubmitting}
          className="w-full rounded-md bg-civic-600 px-4 py-2 font-semibold text-white hover:bg-civic-700 disabled:opacity-50"
        >
          {isSubmitting ? "Submitting..." : "Submit Report"}
        </button>
      </form>
    </div>
  );
}
