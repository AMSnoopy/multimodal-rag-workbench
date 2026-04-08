/**
 * 对话历史 API
 * 与后端 SQLite 数据库交互
 */

const API_BASE_URL = 'http://localhost:8000';

export interface ContentBlock {
  type: 'text' | 'image' | 'audio' | 'pdf';
  content: string;
  thumbnail?: string;
  transcription?: string;
  filename?: string;
  filesize?: number;
}

export interface DBMessage {
  id: string;
  role: 'user' | 'assistant';
  contentBlocks: ContentBlock[];
  references: any[];
  timestamp: string;
}

export interface DBConversation {
  id: string;
  title: string;
  timestamp: string;
  messageCount: number;
  messages: DBMessage[];
}

/**
 * 获取所有对话列表
 */
export async function getConversations(): Promise<DBConversation[]> {
  const response = await fetch(`${API_BASE_URL}/api/conversations`);
  if (!response.ok) {
    throw new Error('获取对话列表失败');
  }
  return response.json();
}

/**
 * 创建新对话
 */
export async function createConversation(title: string = '新对话'): Promise<DBConversation> {
  const response = await fetch(`${API_BASE_URL}/api/conversations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title })
  });
  if (!response.ok) {
    throw new Error('创建对话失败');
  }
  return response.json();
}

/**
 * 获取单个对话详情
 */
export async function getConversation(convId: string): Promise<DBConversation> {
  const response = await fetch(`${API_BASE_URL}/api/conversations/${convId}`);
  if (!response.ok) {
    throw new Error('获取对话详情失败');
  }
  return response.json();
}

/**
 * 更新对话标题
 */
export async function updateConversation(convId: string, title: string): Promise<DBConversation> {
  const response = await fetch(`${API_BASE_URL}/api/conversations/${convId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title })
  });
  if (!response.ok) {
    throw new Error('更新对话失败');
  }
  return response.json();
}

/**
 * 删除对话
 */
export async function deleteConversation(convId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/conversations/${convId}`, {
    method: 'DELETE'
  });
  if (!response.ok) {
    throw new Error('删除对话失败');
  }
}

/**
 * 向对话添加消息
 */
export async function addMessage(
  convId: string,
  role: 'user' | 'assistant',
  contentBlocks: ContentBlock[],
  references: any[] = []
): Promise<DBMessage> {
  const response = await fetch(`${API_BASE_URL}/api/conversations/${convId}/messages`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      role,
      contentBlocks,
      references
    })
  });
  if (!response.ok) {
    throw new Error('添加消息失败');
  }
  return response.json();
}

/**
 * 获取对话的所有消息
 */
export async function getMessages(convId: string): Promise<DBMessage[]> {
  const response = await fetch(`${API_BASE_URL}/api/conversations/${convId}/messages`);
  if (!response.ok) {
    throw new Error('获取消息失败');
  }
  return response.json();
}
