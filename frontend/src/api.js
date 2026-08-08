import axios from "axios";
import { getToken } from "./auth";

const api = axios.create({
  baseURL: "/api",
});

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;

export function getErrorMessage(err) {
  return (
    err.response?.data?.error ||
    err.response?.data?.msg ||
    err.response?.data?.message ||
    "Something went wrong"
  );
}