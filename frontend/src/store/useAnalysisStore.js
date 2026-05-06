import { create } from "zustand";

export const useAnalysisStore = create((set) => ({
  file: null,
  previewUrl: "",
  symbol: "",
  loading: false,
  result: null,
  error: "",
  setFile: (file) =>
    set({
      file,
      previewUrl: file ? URL.createObjectURL(file) : "",
      result: null,
      error: "",
    }),
  setSymbol: (symbol) => set({ symbol }),
  setLoading: (loading) => set({ loading }),
  setResult: (result) => set({ result, error: "" }),
  setError: (error) => set({ error }),
}));
