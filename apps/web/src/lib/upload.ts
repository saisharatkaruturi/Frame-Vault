// Story upload with real byte progress and cancellation (fetch cannot report upload progress).
import { API, ApiError, apiHeaders, newIdempotencyKey, toApiError, type Upload } from "./api";

export interface UploadHandle {
  promise: Promise<Upload>;
  cancel: () => void;
}

export function uploadStory(projectId: string, file: File, onProgress: (fraction: number) => void): UploadHandle {
  const xhr = new XMLHttpRequest();
  const promise = new Promise<Upload>((resolve, reject) => {
    xhr.open("POST", `${API}/projects/${encodeURIComponent(projectId)}/files`);
    xhr.withCredentials = true;
    apiHeaders("POST", { "Idempotency-Key": newIdempotencyKey() }).forEach((v, k) => xhr.setRequestHeader(k, v));
    xhr.upload.onprogress = (e) => { if (e.lengthComputable) onProgress(e.loaded / e.total); };
    xhr.onload = () => {
      let body: unknown = null;
      try { body = JSON.parse(xhr.responseText); } catch { /* not JSON */ }
      if (xhr.status >= 200 && xhr.status < 300) resolve(body as Upload);
      else reject(toApiError(xhr.status, body, xhr.getResponseHeader("X-Request-ID")));
    };
    xhr.onerror = () => reject(new ApiError(0, "network", "The upload was interrupted.",
      "Check your connection and try again."));
    xhr.onabort = () => reject(new ApiError(0, "upload.cancelled", "Upload cancelled."));
    const form = new FormData();
    form.append("file", file, file.name);
    xhr.send(form);
  });
  return { promise, cancel: () => xhr.abort() };
}
