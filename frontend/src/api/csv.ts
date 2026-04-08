// CSV 数据分析 API 适配器

const API_BASE_URL = 'http://localhost:8000';

export interface CSVFile {
  name: string;
  rows: number;
  columns: number;
  column_names: string[];
}

export interface CSVUploadResponse {
  success: boolean;
  message: string;
  data?: CSVFile;
}

export interface CSVListResponse {
  success: boolean;
  data: CSVFile[];
  count: number;
}

export interface CSVPreviewResponse {
  success: boolean;
  data: {
    name: string;
    total_rows: number;
    total_columns: number;
    columns: string[];
    preview: Record<string, any>[];
  };
}

export class CSVAPI {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  /**
   * 上传 CSV 文件
   */
  async uploadCSV(file: File, name?: string): Promise<CSVUploadResponse> {
    try {
      const formData = new FormData();
      formData.append('file', file);
      if (name) {
        formData.append('name', name);
      }

      console.log('📤 上传 CSV 文件:', file.name, file.size);

      const response = await fetch(`${this.baseUrl}/api/csv/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || '上传失败');
      }

      const result = await response.json();
      console.log('✅ CSV 上传成功:', result);
      return result;
    } catch (error) {
      console.error('CSV 上传失败:', error);
      throw error;
    }
  }

  /**
   * 获取已上传的 CSV 文件列表
   */
  async listCSV(): Promise<CSVListResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/csv/list`);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('获取 CSV 列表失败:', error);
      throw error;
    }
  }

  /**
   * 预览 CSV 数据
   */
  async previewCSV(csvName: string, rows: number = 5): Promise<CSVPreviewResponse> {
    try {
      const response = await fetch(`${this.baseUrl}/api/csv/preview/${csvName}?rows=${rows}`);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('CSV 预览失败:', error);
      throw error;
    }
  }

  /**
   * 查询 CSV 数据
   */
  async queryCSV(query: string, csvName: string = 'default'): Promise<string> {
    try {
      const response = await fetch(`${this.baseUrl}/api/csv/query?query=${encodeURIComponent(query)}&csv_name=${csvName}`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      return result.content;
    } catch (error) {
      console.error('CSV 查询失败:', error);
      throw error;
    }
  }

  /**
   * 删除指定的 CSV 数据
   */
  async deleteCSV(csvName: string): Promise<{ success: boolean; message: string }> {
    try {
      const response = await fetch(`${this.baseUrl}/api/csv/delete/${csvName}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('删除 CSV 失败:', error);
      throw error;
    }
  }

  /**
   * 清除所有 CSV 数据
   */
  async clearAllCSV(): Promise<{ success: boolean; message: string }> {
    try {
      const response = await fetch(`${this.baseUrl}/api/csv/clear`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('清除 CSV 失败:', error);
      throw error;
    }
  }
}

// 创建默认实例
export const csvAPI = new CSVAPI();
