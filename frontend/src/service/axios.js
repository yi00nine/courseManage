import axios from 'axios';
import router from '../router/index.js';
axios.defaults.timeout = 300000;
axios.defaults.baseURL = import.meta.env.VITE_APP_API_HOST;
axios.defaults.withCredentials = false;
axios.defaults.headers.post['Content-Type'] = 'application/json';
// axios.defaults.headers.authorization = `Bearer ${localStorage.getItem('token') || ''}`;

axios.interceptors.request.use(
  (config) => {
    // 每次请求前，从 localStorage 读取最新 token 并设置
    const token = localStorage.getItem('token') || '';
    config.headers.authorization = `Bearer ${token}`;
    return config;
  },
  (error) => Promise.reject(error)
);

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
      console.log("Error response data:", status);
      if (data && typeof data === 'object' && 'code' in data && 'message' in data) {
        error.message = data.message;
        error.code = data.code;
      } else {
        error.message = `请求失败 (${status})`;
      }
      if (status == 403) {
        localStorage.removeItem('token');
        router.push('/login');
        console.log("Redirecting to login due to 403 error");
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
