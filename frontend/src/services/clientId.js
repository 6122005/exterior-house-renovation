const STORAGE_KEY = "exteriorPlannerClientId";
const OWN_ID_KEY = "exteriorPlannerOwnClientId";

export function getClientId() {
  let id = localStorage.getItem(STORAGE_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(STORAGE_KEY, id);
  }
  if (!localStorage.getItem(OWN_ID_KEY)) {
    localStorage.setItem(OWN_ID_KEY, id);
  }
  return id;
}

/** Shared demo projects use a fixed browser id (reset when the server restarts). */
export function useSampleClientId(sampleClientId) {
  const current = getClientId();
  if (current !== sampleClientId) {
    localStorage.setItem(OWN_ID_KEY, current);
    localStorage.setItem(STORAGE_KEY, sampleClientId);
  }
}

export function restoreOwnClientId() {
  const own = localStorage.getItem(OWN_ID_KEY);
  if (own) {
    localStorage.setItem(STORAGE_KEY, own);
  }
}
