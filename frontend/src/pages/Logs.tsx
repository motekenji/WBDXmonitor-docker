import React, { useState, useEffect } from 'react';
import {
  Card,
  Table,
  Select,
  DatePicker,
  Button,
  Space,
  Tag,
  message,
  Popconfirm,
  Input,
} from 'antd';
import {
  ReloadOutlined,
  DeleteOutlined,
  SearchOutlined,
  DownloadOutlined,
} from '@ant-design/icons';
import axios from 'axios';
import dayjs from 'dayjs';

const { RangePicker } = DatePicker;
const { Option } = Select;

interface LogEntry {
  id: string;
  timestamp: string;
  platform: string;
  level: 'INFO' | 'WARNING' | 'ERROR';
  message: string;
}

interface LogsResponse {
  logs: LogEntry[];
  total: number;
  page: number;
  per_page: number;
}

const Logs: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [total, setTotal] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [platforms, setPlatforms] = useState<string[]>([]);
  const [selectedPlatform, setSelectedPlatform] = useState<string>('all');
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs, dayjs.Dayjs] | null>(null);
  const [searchKeyword, setSearchKeyword] = useState('');

  const API_BASE = '/api';

  // 获取可用平台列表
  const fetchPlatforms = async () => {
    try {
      const response = await axios.get(`${API_BASE}/logs/platforms`);
      setPlatforms(response.data.platforms || []);
    } catch (error) {
      console.error('获取平台列表失败:', error);
    }
  };

  // 获取日志数据
  const fetchLogs = async (page = 1, size = pageSize) => {
    setLoading(true);
    try {
      const params: any = {
        page,
        per_page: size,
      };

      if (selectedPlatform !== 'all') {
        params.platform = selectedPlatform;
      }

      if (dateRange) {
        params.start_date = dateRange[0].format('YYYY-MM-DD');
        params.end_date = dateRange[1].format('YYYY-MM-DD');
      }

      if (searchKeyword.trim()) {
        params.keyword = searchKeyword.trim();
      }

      const response = await axios.get(`${API_BASE}/logs`, { params });
      const data: LogsResponse = response.data;
      
      setLogs(data.logs || []);
      setTotal(data.total || 0);
      setCurrentPage(data.page || 1);
    } catch (error) {
      console.error('获取日志失败:', error);
      message.error('获取日志失败');
    } finally {
      setLoading(false);
    }
  };

  // 清空日志
  const clearLogs = async () => {
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/logs/clear`);
      message.success('日志清空成功');
      await fetchLogs(1);
    } catch (error) {
      console.error('清空日志失败:', error);
      message.error('清空日志失败');
    } finally {
      setLoading(false);
    }
  };

  // 导出日志
  const exportLogs = async () => {
    try {
      const params: any = {};

      if (selectedPlatform !== 'all') {
        params.platform = selectedPlatform;
      }

      if (dateRange) {
        params.start_date = dateRange[0].format('YYYY-MM-DD');
        params.end_date = dateRange[1].format('YYYY-MM-DD');
      }

      if (searchKeyword.trim()) {
        params.keyword = searchKeyword.trim();
      }

      // 获取所有日志数据
      params.page = 1;
      params.per_page = 10000; // 大数量导出

      const response = await axios.get(`${API_BASE}/logs`, { params });
      const data: LogsResponse = response.data;
      
      // 转换为CSV格式
      const csvContent = [
        ['时间', '平台', '级别', '消息'].join(','),
        ...data.logs.map(log => [
          log.timestamp,
          log.platform,
          log.level,
          `"${log.message.replace(/"/g, '""')}"`
        ].join(','))
      ].join('\n');

      // 下载文件
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      const url = URL.createObjectURL(blob);
      link.setAttribute('href', url);
      link.setAttribute('download', `monitor_logs_${dayjs().format('YYYY-MM-DD_HH-mm-ss')}.csv`);
      link.style.visibility = 'hidden';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      message.success('日志导出成功');
    } catch (error) {
      console.error('导出日志失败:', error);
      message.error('导出日志失败');
    }
  };

  // 搜索日志
  const handleSearch = () => {
    setCurrentPage(1);
    fetchLogs(1);
  };

  // 重置筛选
  const handleReset = () => {
    setSelectedPlatform('all');
    setDateRange(null);
    setSearchKeyword('');
    setCurrentPage(1);
    fetchLogs(1);
  };

  useEffect(() => {
    fetchPlatforms();
    fetchLogs();
  }, []);

  useEffect(() => {
    if (currentPage > 1) {
      fetchLogs(currentPage, pageSize);
    }
  }, [selectedPlatform, dateRange]);

  const columns = [
    {
      title: '时间',
      dataIndex: 'timestamp',
      key: 'timestamp',
      width: 180,
      render: (timestamp: string) => (
        <span style={{ fontFamily: 'monospace' }}>
          {dayjs(timestamp).format('YYYY-MM-DD HH:mm:ss')}
        </span>
      ),
    },
    {
      title: '平台',
      dataIndex: 'platform',
      key: 'platform',
      width: 100,
      render: (platform: string) => {
        const colors: { [key: string]: string } = {
          weibo: 'red',
          bilibili: 'blue',
          douyin: 'purple',
          xiaohongshu: 'pink',
          system: 'green',
        };
        return <Tag color={colors[platform] || 'default'}>{platform}</Tag>;
      },
    },
    {
      title: '级别',
      dataIndex: 'level',
      key: 'level',
      width: 80,
      render: (level: string) => {
        const colors: { [key: string]: string } = {
          INFO: 'blue',
          WARNING: 'orange',
          ERROR: 'red',
        };
        return <Tag color={colors[level] || 'default'}>{level}</Tag>;
      },
    },
    {
      title: '消息',
      dataIndex: 'message',
      key: 'message',
      ellipsis: true,
      render: (message: string) => (
        <span style={{ fontFamily: 'monospace', fontSize: '12px' }}>
          {message}
        </span>
      ),
    },
  ];

  return (
    <div>
      <Card
        title="运行日志"
        extra={
          <Space>
            <Button
              icon={<DownloadOutlined />}
              onClick={exportLogs}
            >
              导出日志
            </Button>
            <Button
              icon={<ReloadOutlined />}
              onClick={() => fetchLogs(currentPage)}
              loading={loading}
            >
              刷新
            </Button>
            <Popconfirm
              title="确定要清空所有日志吗？"
              description="此操作不可恢复，请谨慎操作。"
              onConfirm={clearLogs}
              okText="确定"
              cancelText="取消"
            >
              <Button
                danger
                icon={<DeleteOutlined />}
              >
                清空日志
              </Button>
            </Popconfirm>
          </Space>
        }
      >
        {/* 筛选条件 */}
        <div style={{ marginBottom: 16 }}>
          <Space wrap>
            <Select
              value={selectedPlatform}
              onChange={setSelectedPlatform}
              style={{ width: 120 }}
            >
              <Option value="all">全部平台</Option>
              {platforms.map(platform => (
                <Option key={platform} value={platform}>
                  {platform}
                </Option>
              ))}
            </Select>
            
            <RangePicker
              value={dateRange}
              onChange={(dates) => setDateRange(dates as [dayjs.Dayjs, dayjs.Dayjs] | null)}
              format="YYYY-MM-DD"
              placeholder={['开始日期', '结束日期']}
            />
            
            <Input
              placeholder="搜索关键词"
              value={searchKeyword}
              onChange={(e) => setSearchKeyword(e.target.value)}
              onPressEnter={handleSearch}
              style={{ width: 200 }}
              suffix={<SearchOutlined />}
            />
            
            <Button
              type="primary"
              icon={<SearchOutlined />}
              onClick={handleSearch}
            >
              搜索
            </Button>
            
            <Button onClick={handleReset}>
              重置
            </Button>
          </Space>
        </div>

        {/* 日志表格 */}
        <Table
          columns={columns}
          dataSource={logs}
          rowKey="id"
          loading={loading}
          pagination={{
            current: currentPage,
            pageSize: pageSize,
            total: total,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
            onChange: (page, size) => {
              setCurrentPage(page);
              setPageSize(size || 50);
              fetchLogs(page, size);
            },
            onShowSizeChange: (_, size) => {
              setPageSize(size);
              setCurrentPage(1);
              fetchLogs(1, size);
            },
          }}
          scroll={{ x: 800 }}
          size="small"
        />
      </Card>
    </div>
  );
};

export default Logs;