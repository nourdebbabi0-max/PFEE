import axios from "axios";
import { getToken } from "../utils/storage";

const rawBase =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8010";
const apiBase = `${String(rawBase).replace(/\/$/, "")}/api`;

const instance = axios.create({
  baseURL: apiBase,
  headers: {
    "Content-Type": "application/json",
  },
});

instance.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default instance;