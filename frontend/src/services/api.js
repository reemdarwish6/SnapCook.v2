import axios from "axios"

const API = axios.create({
  baseURL: "/api",
  timeout: 15000,
})

API.interceptors.request.use(function(config) {
  const token = localStorage.getItem("token")
  if (token) config.headers.Authorization = "Bearer " + token
  return config
})

export const register            = function(data)       { return API.post("/auth/register", data) }
export const login               = function(data)       { return API.post("/auth/login", data) }
export const getMe               = function()           { return API.get("/auth/me") }
export const updatePreferences   = function(data)       { return API.patch("/auth/preferences", data) }
export const getInventory        = function()           { return API.get("/inventory/") }
export const addInventoryItem    = function(data)       { return API.post("/inventory/", data) }
export const updateInventoryItem = function(id, data)   { return API.patch("/inventory/" + id, data) }
export const consumeItem         = function(id)         { return API.post("/inventory/" + id + "/consume") }
export const deleteItem          = function(id)         { return API.delete("/inventory/" + id) }
export const getExpiringItems    = function(days)       { return API.get("/inventory/expiring?days=" + (days || 3)) }
export const exportInventoryCSV  = function()           { return API.get("/inventory/export", { responseType: "blob" }) }
export const getRecommendations  = function(limit)      { return API.get("/recipes/recommend?limit=" + (limit || 10)) }
export const getAllRecipes        = function()           { return API.get("/recipes/") }
export const lookupBarcode       = function(barcode)    { return API.get("/barcode/" + barcode) }
export const nlpQuery            = function(query)      { return API.post("/nlp/query", { query: query }) }
export const detectFood          = function(formData)   { return API.post("/vision/detect", formData, { headers: { "Content-Type": "multipart/form-data" } }) }
export const getDashboardSummary  = function()          { return API.get("/analytics/summary") }
export const getCategoryBreakdown = function()          { return API.get("/analytics/categories") }
export const getExpiryTimeline    = function(days)      { return API.get("/analytics/timeline?days=" + (days || 14)) }
export const getWasteInsights     = function()          { return API.get("/analytics/waste") }
export const getFeatureUsage      = function()          { return API.get("/analytics/usage") }
