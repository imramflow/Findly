import axios from 'axios';

// Create axios instance with base URL
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Analysis API calls
export const analysisAPI = {
  /**
   * Start a new analysis
   */
  startAnalysis: async (url, language = 'en', includeBacklinks = false) => {
    try {
      const response = await apiClient.post('/analyze', {
        url,
        language,
        include_backlinks: includeBacklinks,
      });
      return {
        success: true,
        data: response.data,
      };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || error.message,
      };
    }
  },

  /**
   * Get analysis status and results
   */
  getAnalysis: async (jobId) => {
    try {
      const response = await apiClient.get(`/analysis/${jobId}`);
      return {
        success: true,
        data: response.data,
      };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || error.message,
      };
    }
  },

  /**
   * Get all analyses with pagination
   */
  getAnalyses: async (page = 1, perPage = 10) => {
    try {
      const response = await apiClient.get('/analyses', {
        params: {
          page,
          per_page: perPage,
        },
      });
      return {
        success: true,
        data: response.data,
      };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || error.message,
      };
    }
  },

  /**
   * Delete an analysis
   */
  deleteAnalysis: async (jobId) => {
    try {
      const response = await apiClient.delete(`/analysis/${jobId}`);
      return {
        success: true,
        data: response.data,
      };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || error.message,
      };
    }
  },

  /**
   * Get PDF report
   */
  getReport: async (jobId) => {
    try {
      const response = await apiClient.get(`/analysis/${jobId}/report`, {
        responseType: 'blob',
      });
      return {
        success: true,
        data: response.data,
      };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || error.message,
      };
    }
  },

  /**
   * Get app status
   */
  getStatus: async () => {
    try {
      const response = await apiClient.get('/status');
      return {
        success: true,
        data: response.data,
      };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || error.message,
      };
    }
  },
};

/**
 * Poll for analysis status
 * Returns promise that resolves when analysis is complete
 */
export const pollAnalysisStatus = (jobId, interval = 2000, maxAttempts = 300) => {
  return new Promise((resolve, reject) => {
    let attempts = 0;

    const poll = async () => {
      attempts++;

      if (attempts > maxAttempts) {
        reject(new Error('Analysis timeout - took too long'));
        return;
      }

      try {
        const result = await analysisAPI.getAnalysis(jobId);

        if (!result.success) {
          reject(new Error(result.error));
          return;
        }

        const analysis = result.data;

        if (analysis.status === 'completed') {
          resolve(analysis);
        } else if (analysis.status === 'failed') {
          reject(new Error(analysis.error_message || 'Analysis failed'));
        } else {
          // Still processing, poll again
          setTimeout(poll, interval);
        }
      } catch (error) {
        reject(error);
      }
    };

    poll();
  });
};

export default apiClient;
