import axios from "axios";
import { getClientId } from "./clientId";

const apiBase = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

/** Browser `<img src>` and similar — must hit the API host when UI is on Vercel. */
export function apiAssetUrl(path) {
  const normalized = path.startsWith("/") ? path : `/${path}`;
  return apiBase ? `${apiBase}${normalized}` : normalized;
}

export const api = axios.create({
  baseURL: apiBase,
  timeout: 60000,
});

api.interceptors.request.use((config) => {
  config.headers["X-Client-Id"] = getClientId();
  return config;
});

export function errorMessage(error) {
  if (!error?.response) {
    return "Cannot reach the server. Start the backend and refresh this page.";
  }
  const detail = error.response.data?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || "Invalid value").join(" ");
  }
  return "Something went wrong. Please try again.";
}

export function listProjects() {
  return api.get("/api/projects").then((response) => response.data);
}

export function createProject(name) {
  return api.post("/api/projects", { name }).then((response) => response.data);
}

export function getProject(projectId) {
  return api.get(`/api/projects/${projectId}`).then((response) => response.data);
}

export function renameProject(projectId, name) {
  return api.put(`/api/projects/${projectId}`, { name }).then((response) => response.data);
}

export function deleteProject(projectId) {
  return api.delete(`/api/projects/${projectId}`);
}

export function uploadImage(projectId, file, onProgress) {
  const body = new FormData();
  body.append("file", file);
  return api
    .post(`/api/projects/${projectId}/image`, body, {
      onUploadProgress: onProgress,
    })
    .then((response) => response.data);
}

export async function fetchImageObjectUrl(projectId) {
  const response = await api.get(`/api/projects/${projectId}/image`, {
    params: { kind: "processed" },
    responseType: "blob",
  });
  return URL.createObjectURL(response.data);
}

export function listRegions(projectId) {
  return api.get(`/api/projects/${projectId}/regions`).then((response) => response.data);
}

export function createRegion(projectId, payload) {
  return api.post(`/api/projects/${projectId}/regions`, payload).then((response) => response.data);
}

export function updateRegion(projectId, regionId, payload) {
  return api
    .put(`/api/projects/${projectId}/regions/${regionId}`, payload)
    .then((response) => response.data);
}

export function deleteRegion(projectId, regionId) {
  return api.delete(`/api/projects/${projectId}/regions/${regionId}`);
}

export function checkHealth() {
  return api.get("/api/health").then((response) => response.data);
}

export function getMeasurements(projectId) {
  return api.get(`/api/projects/${projectId}/measurements`).then((response) => response.data);
}

export function setScale(projectId, payload) {
  return api.put(`/api/projects/${projectId}/scale`, payload).then((response) => response.data);
}

export function listMaterials(category) {
  return api
    .get("/api/materials", { params: category ? { category } : {} })
    .then((response) => response.data);
}

export function updateMaterial(materialId, payload) {
  return api.put(`/api/materials/${materialId}`, payload).then((response) => response.data);
}

export function listDesigns(projectId) {
  return api.get(`/api/projects/${projectId}/designs`).then((response) => response.data);
}

export function createDesign(projectId, payload) {
  return api.post(`/api/projects/${projectId}/designs`, payload).then((response) => response.data);
}

export function activateDesign(projectId, designId) {
  return api
    .put(`/api/projects/${projectId}/designs/${designId}/activate`)
    .then((response) => response.data);
}

export function saveAssignments(projectId, designId, assignments) {
  return api
    .put(`/api/projects/${projectId}/designs/${designId}/assignments`, { assignments })
    .then((response) => response.data);
}

export function redesign(projectId, designId) {
  return api
    .post(`/api/projects/${projectId}/designs/${designId}/redesign`)
    .then((response) => response.data);
}

export function calculateEstimate(projectId, designId) {
  return api
    .post(`/api/projects/${projectId}/designs/${designId}/estimate`)
    .then((response) => response.data);
}

export function getEstimate(projectId, designId) {
  return api
    .get(`/api/projects/${projectId}/designs/${designId}/estimate`)
    .then((response) => response.data);
}

export function updateDesignRates(projectId, designId, updates) {
  return api
    .put(`/api/projects/${projectId}/designs/${designId}/assignment-rates`, { updates })
    .then((response) => response.data);
}

export async function downloadReport(projectId, designId, designName) {
  const response = await api.get(`/api/projects/${projectId}/designs/${designId}/report`, {
    responseType: "blob",
  });
  const url = URL.createObjectURL(response.data);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${(designName || "estimate").replace(/\s+/g, "_")}_report.pdf`;
  link.click();
  URL.revokeObjectURL(url);
}

export async function fetchPreviewObjectUrl(projectId, designId) {
  const response = await api.get(`/api/projects/${projectId}/designs/${designId}/preview`, {
    responseType: "blob",
  });
  return URL.createObjectURL(response.data);
}
