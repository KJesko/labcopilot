async function parseResponse(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || data.message || "请求失败，请检查后端是否已启动。");
  }
  return data;
}

export async function apiGet(path) {
  const response = await fetch(path);
  return parseResponse(response);
}

export async function apiPostJson(path, payload) {
  const response = await fetch(path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  return parseResponse(response);
}

export async function apiPostForm(path, formData) {
  const response = await fetch(path, {
    method: "POST",
    body: formData,
  });
  return parseResponse(response);
}

export async function apiPatchJson(path, payload) {
  const response = await fetch(path, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  return parseResponse(response);
}
