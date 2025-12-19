import axios from 'axios';
axios.defaults.timeout = 300000;
axios.defaults.baseURL = import.meta.env.VITE_APP_API_HOST;
axios.defaults.withCredentials = false;
axios.defaults.headers.post['Content-Type'] = 'application/json';

// 响应拦截器 - 自动处理 ApiResponse 格式
axios.interceptors.response.use(
  (response) => {
    console.log(response)
    
    // 如果不是 ApiResponse 格式，直接返回
    return response.data;
  },
  (error) => {
    // 处理 HTTP 错误
    if (error.response) {
      const { status, data } = error.response;
      if (data && typeof data === 'object' && 'code' in data && 'message' in data) {
        error.message = data.message;
        error.code = data.code;
      } else {
        error.message = `请求失败 (${status})`;
      }
    }
    return Promise.reject(error);
  }
);
export const get = (url, params) => {
  return new Promise((resolve, reject) => {
    axios
      .get(url, {
        params: params,
      })
      .then((response) => {
        resolve(response);
      })
      .catch((err) => {
        reject(err);
      });
  });
};

export const post = (url, data, options) => {
  const isFormData = data instanceof FormData;
  const headers = {
    ...(isFormData ? { "Content-Type": "multipart/form-data" } : {}),
    ...(options?.headers || {}) // 合并用户自定义headers
  };
  return new Promise((resolve, reject) => {
    axios
      .post(url, data, { ...options, headers })
      .then((response) => {
        resolve(response);
      })
      .catch((err) => {
        reject(err);
      });
  });
};



export const put = (url, data, options) => {
  const isFormData = data instanceof FormData;
  const headers = {
    ...(isFormData ? { "Content-Type": "multipart/form-data" } : {}),
    ...(options?.headers || {}) // 合并用户自定义headers
  };
  return new Promise((resolve, reject) => {
    axios
      .put(url, data, { ...options, headers })
      .then((response) => {
        resolve(response);
      })
      .catch((err) => {
        reject(err);
      });
  });
};

export const del = (url, params) => {
  return new Promise((resolve, reject) => {
    axios
      .delete(url, {
        params: params,
      })
      .then((response) => {
        resolve(response);
      })
      .catch((err) => {
        reject(err);
      });
  });
};
