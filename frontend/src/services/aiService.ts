import { api } from "./api";
import type { AIAnalysis } from "../types/ai";

export async function analyzeImage(image: File, description: string): Promise<AIAnalysis> {
  const formData = new FormData();
  formData.append("image", image);
  formData.append("description", description);

  const { data } = await api.post<AIAnalysis>("/api/ai/analyze-image", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}
