export function extractApiError(error) {
  if (error == null || error === "") {
    return "Une erreur inattendue est survenue.";
  }

  // Erreur réseau / navigateur
  if (error instanceof Error && error.message) {
    if (/failed to fetch|networkerror|load failed|network request failed/i.test(error.message)) {
      return "Impossible de joindre l’API. Vérifie que le backend tourne et que VITE_API_BASE_URL dans .env correspond au port uvicorn (ex. http://127.0.0.1:8000).";
    }
    return error.message;
  }

  // apiRequest lève { status, data }
  if (
    typeof error === "object" &&
    error !== null &&
    "data" in error &&
    ("status" in error || typeof error.status === "number")
  ) {
    return extractApiError(error.data);
  }

  if (typeof error === "string") {
    return error;
  }

  if (typeof error?.detail === "string") {
    return error.detail;
  }

  if (typeof error?.message === "string") {
    return error.message;
  }

  if (typeof error?.detail?.detail === "string") {
    return error.detail.detail;
  }

  if (typeof error?.detail?.code === "string") {
    switch (error.detail.code) {
      case "AUTH_FAILED":
        return "Email ou mot de passe incorrect.";
      case "ACCOUNT_TEMP_BLOCKED":
        return "Accès temporairement restreint. Veuillez réessayer plus tard.";
      case "ACCOUNT_INACTIVE":
        return "Compte désactivé.";
      case "ACCOUNT_NOT_ACTIVATED":
        return "Compte non activé.";
      default:
        return error.detail.detail || "Une erreur inattendue est survenue.";
    }
  }

  return "Une erreur inattendue est survenue.";
}
