import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";

export async function analyzeChart({ file, symbol, mode = "basic", saveResult = false }) {
  const formData = new FormData();
  formData.append("image", file);
  formData.append("symbol", symbol || "UNKNOWN");
  formData.append("mode", mode);
  formData.append("save_result", String(saveResult));

  const response = await axios.post(`${API_BASE_URL}/analyze`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}
