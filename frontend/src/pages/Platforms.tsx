import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Button,
  Input,
  List,
  message,
  Modal,
  Space,
  Tag,
  Popconfirm,
} from 'antd';
import {
  PlusOutlined,
  DeleteOutlined,
  WeiboOutlined,
  YoutubeOutlined,
} from '@ant-design/icons';
import axios from 'axios';

interface DouyinItem {
  url: string;
  nickname: string;
}

interface XiaohongshuItem {
  url: string;
  nickname: string;
}

interface PlatformData {
  weibo_uids: string[];
  bilibili_names: string[];
  douyin_urls: (string | DouyinItem)[];
  xiaohongshu_urls: (string | XiaohongshuItem)[];
}

const Platforms: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [platformData, setPlatformData] = useState<PlatformData>({
    weibo_uids: [],
    bilibili_names: [],
    douyin_urls: [],
    xiaohongshu_urls: []
  });
  const [modalVisible, setModalVisible] = useState(false);
  const [modalType, setModalType] = useState<'weibo' | 'bilibili' | 'douyin' | 'xiaohongshu'>('weibo');
  const [inputValue, setInputValue] = useState('');
  const [nicknameValue, setNicknameValue] = useState('');

  const API_BASE = '/api';

  // 获取平台数据
  const fetchPlatformData = async () => {
    try {
      const [weiboRes, bilibiliRes, douyinRes, xiaohongshuRes] = await Promise.all([
        axios.get(`${API_BASE}/platforms/weibo`),
        axios.get(`${API_BASE}/platforms/bilibili`),
        axios.get(`${API_BASE}/platforms/douyin`),
        axios.get(`${API_BASE}/platforms/xiaohongshu`),
      ]);
      
      setPlatformData({
        weibo_uids: weiboRes.data.uids || [],
        bilibili_names: bilibiliRes.data.names || [],
        douyin_urls: douyinRes.data.urls || [],
        xiaohongshu_urls: xiaohongshuRes.data.urls || [],
      });
    } catch (error) {
      console.error('获取平台数据失败:', error);
      message.error('获取平台数据失败');
    }
  };

  // 添加微博UID
  const addWeiboUid = async (uid: string) => {
    if (!uid.trim()) {
      message.error('请输入有效的微博UID');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/platforms/weibo`, { uid: uid.trim() });
      message.success('微博UID添加成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('添加微博UID失败:', error);
      message.error('添加失败');
    } finally {
      setLoading(false);
    }
  };

  // 删除微博UID
  const deleteWeiboUid = async (uid: string) => {
    setLoading(true);
    try {
      await axios.delete(`${API_BASE}/platforms/weibo/${uid}`);
      message.success('微博UID删除成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('删除微博UID失败:', error);
      message.error('删除失败');
    } finally {
      setLoading(false);
    }
  };

  // 添加B站昵称
  const addBilibiliName = async (name: string) => {
    if (!name.trim()) {
      message.error('请输入有效的B站昵称');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/platforms/bilibili`, { name: name.trim() });
      message.success('B站昵称添加成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('添加B站昵称失败:', error);
      message.error('添加失败');
    } finally {
      setLoading(false);
    }
  };

  // 删除B站昵称
  const deleteBilibiliName = async (name: string) => {
    setLoading(true);
    try {
      await axios.delete(`${API_BASE}/platforms/bilibili/${encodeURIComponent(name)}`);
      message.success('B站昵称删除成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('删除B站昵称失败:', error);
      message.error('删除失败');
    } finally {
      setLoading(false);
    }
  };

  // 添加抖音URL
  const addDouyinUrl = async (url: string, nickname: string) => {
    if (!url.trim()) {
      message.error('请输入有效的抖音URL');
      return;
    }
    
    if (!nickname.trim()) {
      message.error('请输入昵称');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/platforms/douyin`, { url: url.trim(), nickname: nickname.trim() });
      message.success('抖音URL添加成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('添加抖音URL失败:', error);
      message.error('添加失败');
    } finally {
      setLoading(false);
    }
  };

  // 删除抖音URL
  const deleteDouyinUrl = async (url: string) => {
    setLoading(true);
    try {
      await axios.delete(`${API_BASE}/platforms/douyin/${encodeURIComponent(url)}`);
      message.success('抖音URL删除成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('删除抖音URL失败:', error);
      message.error('删除失败');
    } finally {
      setLoading(false);
    }
  };

  // 获取抖音URL（兼容新旧格式）
  const getDouyinUrl = (item: string | DouyinItem): string => {
    return typeof item === 'string' ? item : item.url;
  };

  // 获取抖音昵称（兼容新旧格式）
  const getDouyinNickname = (item: string | DouyinItem): string => {
    return typeof item === 'string' ? '' : item.nickname;
  };

  // 添加小红书URL
  const addXiaohongshuUrl = async (url: string, nickname: string) => {
    if (!url.trim()) {
      message.error('请输入有效的小红书URL');
      return;
    }
    
    if (!nickname.trim()) {
      message.error('请输入昵称');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/platforms/xiaohongshu`, { url: url.trim(), nickname: nickname.trim() });
      message.success('小红书URL添加成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('添加小红书URL失败:', error);
      message.error('添加失败');
    } finally {
      setLoading(false);
    }
  };

  // 删除小红书URL
  const deleteXiaohongshuUrl = async (url: string) => {
    setLoading(true);
    try {
      await axios.delete(`${API_BASE}/platforms/xiaohongshu/${encodeURIComponent(url)}`);
      message.success('小红书URL删除成功');
      await fetchPlatformData();
    } catch (error) {
      console.error('删除小红书URL失败:', error);
      message.error('删除失败');
    } finally {
      setLoading(false);
    }
  };

  // 获取小红书URL（兼容新旧格式）
  const getXiaohongshuUrl = (item: string | XiaohongshuItem): string => {
    return typeof item === 'string' ? item : item.url;
  };

  // 获取小红书昵称（兼容新旧格式）
  const getXiaohongshuNickname = (item: string | XiaohongshuItem): string => {
    return typeof item === 'string' ? '' : item.nickname;
  };

  // 打开添加模态框
  const openAddModal = (type: 'weibo' | 'bilibili' | 'douyin' | 'xiaohongshu') => {
    setModalType(type);
    setInputValue('');
    setNicknameValue('');
    setModalVisible(true);
  };

  // 处理模态框确认
  const handleModalOk = async () => {
    if (modalType === 'weibo') {
      await addWeiboUid(inputValue);
    } else if (modalType === 'bilibili') {
      await addBilibiliName(inputValue);
    } else if (modalType === 'douyin') {
      await addDouyinUrl(inputValue, nicknameValue);
    } else if (modalType === 'xiaohongshu') {
      await addXiaohongshuUrl(inputValue, nicknameValue);
    }
    setModalVisible(false);
    setInputValue('');
    setNicknameValue('');
  };

  useEffect(() => {
    fetchPlatformData();
  }, []);

  const getModalTitle = () => {
    const titles = {
      weibo: '添加微博UID',
      bilibili: '添加B站昵称',
      douyin: '添加抖音URL',
      xiaohongshu: '添加小红书URL',
    };
    return titles[modalType];
  };

  const getInputPlaceholder = () => {
    const placeholders = {
      weibo: '请输入微博UID',
      bilibili: '请输入B站昵称',
      douyin: '请输入抖音URL',
      xiaohongshu: '请输入小红书URL',
    };
    return placeholders[modalType];
  };

  return (
    <div>
      <Row gutter={[16, 16]}>
        {/* 微博平台 */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <WeiboOutlined style={{ color: '#ff6b6b' }} />
                微博监控
                <Tag color="red">{platformData.weibo_uids.length} 个UID</Tag>
              </Space>
            }
            extra={
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => openAddModal('weibo')}
              >
                添加UID
              </Button>
            }
          >
            <List
              size="small"
              dataSource={platformData.weibo_uids}
              renderItem={(uid) => (
                <List.Item
                  actions={[
                    <Popconfirm
                      title="确定要删除这个微博UID吗？"
                      onConfirm={() => deleteWeiboUid(uid)}
                      okText="确定"
                      cancelText="取消"
                    >
                      <Button
                        type="text"
                        danger
                        icon={<DeleteOutlined />}
                        size="small"
                      />
                    </Popconfirm>,
                  ]}
                >
                  <span>{uid}</span>
                </List.Item>
              )}
              locale={{ emptyText: '暂无微博UID' }}
            />
          </Card>
        </Col>

        {/* B站平台 */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <YoutubeOutlined style={{ color: '#00a1d6' }} />
                B站监控
                <Tag color="blue">{platformData.bilibili_names.length} 个昵称</Tag>
              </Space>
            }
            extra={
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => openAddModal('bilibili')}
              >
                添加昵称
              </Button>
            }
          >
            <List
              size="small"
              dataSource={platformData.bilibili_names}
              renderItem={(name) => (
                <List.Item
                  actions={[
                    <Popconfirm
                      title="确定要删除这个B站昵称吗？"
                      onConfirm={() => deleteBilibiliName(name)}
                      okText="确定"
                      cancelText="取消"
                    >
                      <Button
                        type="text"
                        danger
                        icon={<DeleteOutlined />}
                        size="small"
                      />
                    </Popconfirm>,
                  ]}
                >
                  <span>{name}</span>
                </List.Item>
              )}
              locale={{ emptyText: '暂无B站昵称' }}
            />
          </Card>
        </Col>

        {/* 抖音平台 */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <span style={{ color: '#000' }}>🎵</span>
                抖音监控
                <Tag color="orange">{platformData.douyin_urls.length} 个URL</Tag>
              </Space>
            }
            extra={
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => openAddModal('douyin')}
              >
                添加URL
              </Button>
            }
          >
            <List
              size="small"
              dataSource={platformData.douyin_urls}
              renderItem={(item) => {
                const url = getDouyinUrl(item);
                const nickname = getDouyinNickname(item);
                return (
                  <List.Item
                    actions={[
                      <Popconfirm
                        title="确定要删除这个抖音URL吗？"
                        onConfirm={() => deleteDouyinUrl(url)}
                        okText="确定"
                        cancelText="取消"
                      >
                        <Button
                          type="text"
                          danger
                          icon={<DeleteOutlined />}
                          size="small"
                        />
                      </Popconfirm>,
                    ]}
                  >
                    <div>
                      {nickname && <div style={{ fontWeight: 'bold', marginBottom: 4 }}>{nickname}</div>}
                      <div style={{ wordBreak: 'break-all', color: '#666', fontSize: '12px' }}>{url}</div>
                    </div>
                  </List.Item>
                );
              }}
              locale={{ emptyText: '暂无抖音URL' }}
            />
          </Card>
        </Col>

        {/* 小红书平台 */}
        <Col xs={24} lg={12}>
          <Card
            title={
              <Space>
                <span style={{ color: '#ff2442' }}>📖</span>
                小红书监控
                <Tag color="magenta">{platformData.xiaohongshu_urls.length} 个URL</Tag>
              </Space>
            }
            extra={
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => openAddModal('xiaohongshu')}
              >
                添加URL
              </Button>
            }
          >
            <List
              size="small"
              dataSource={platformData.xiaohongshu_urls}
              renderItem={(item) => {
                const url = getXiaohongshuUrl(item);
                const nickname = getXiaohongshuNickname(item);
                return (
                  <List.Item
                    actions={[
                      <Popconfirm
                        title="确定要删除这个小红书URL吗？"
                        onConfirm={() => deleteXiaohongshuUrl(url)}
                        okText="确定"
                        cancelText="取消"
                      >
                        <Button
                          type="text"
                          danger
                          icon={<DeleteOutlined />}
                          size="small"
                        />
                      </Popconfirm>,
                    ]}
                  >
                    <div>
                      {nickname && <div style={{ fontWeight: 'bold', marginBottom: 4 }}>{nickname}</div>}
                      <div style={{ wordBreak: 'break-all', color: '#666', fontSize: '12px' }}>{url}</div>
                    </div>
                  </List.Item>
                );
              }}
              locale={{ emptyText: '暂无小红书URL' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 添加/编辑模态框 */}
      <Modal
        title={getModalTitle()}
        open={modalVisible}
        onOk={handleModalOk}
        onCancel={() => {
          setModalVisible(false);
          setInputValue('');
          setNicknameValue('');
        }}
        confirmLoading={loading}
        okText="确定"
        cancelText="取消"
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <Input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder={getInputPlaceholder()}
            onPressEnter={handleModalOk}
          />
          {(modalType === 'douyin' || modalType === 'xiaohongshu') && (
            <Input
              value={nicknameValue}
              onChange={(e) => setNicknameValue(e.target.value)}
              placeholder="请输入昵称"
              onPressEnter={handleModalOk}
            />
          )}
        </div>
      </Modal>
    </div>
  );
};

export default Platforms;