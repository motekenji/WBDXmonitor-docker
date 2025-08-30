import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Button,
  Statistic,
  Switch,
  InputNumber,
  message,
  Space,
  Tag,
  Divider,
} from 'antd';
import {
  PlayCircleOutlined,
  PauseCircleOutlined,
  ReloadOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons';
import axios from 'axios';

interface MonitorStatus {
  status: 'running' | 'stopped';
  interval: number;
  last_run_time: string;
  next_run_time: string;
}

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [monitorStatus, setMonitorStatus] = useState<MonitorStatus>({
    status: 'stopped',
    interval: 30,
    last_run_time: '',
    next_run_time: '',
  });
  const [intervalValue, setIntervalValue] = useState(30);

  const API_BASE = '/api';

  // 获取监控状态
  const fetchMonitorStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE}/monitor/status`);
      setMonitorStatus(response.data);
      setIntervalValue(response.data.interval);
    } catch (error) {
      console.error('获取监控状态失败:', error);
      message.error('获取监控状态失败');
    }
  };

  // 启动/停止监控
  const toggleMonitor = async () => {
    setLoading(true);
    try {
      const action = monitorStatus.status === 'running' ? 'stop' : 'start';
      await axios.post(`${API_BASE}/monitor/${action}`);
      message.success(`监控已${action === 'start' ? '启动' : '停止'}`);
      await fetchMonitorStatus();
    } catch (error) {
      console.error('切换监控状态失败:', error);
      message.error('操作失败');
    } finally {
      setLoading(false);
    }
  };

  // 设置监控间隔
  const updateInterval = async () => {
    if (intervalValue < 1) {
      message.error('监控间隔不能小于1分钟');
      return;
    }
    
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/monitor/interval`, {
        interval: intervalValue
      });
      message.success('监控间隔设置成功');
      await fetchMonitorStatus();
    } catch (error) {
      console.error('设置监控间隔失败:', error);
      message.error('设置失败');
    } finally {
      setLoading(false);
    }
  };

  // 手动执行监控
  const runMonitorNow = async () => {
    setLoading(true);
    try {
      await axios.post(`${API_BASE}/monitor/run`);
      message.success('监控任务已手动执行');
      await fetchMonitorStatus();
    } catch (error) {
      console.error('手动执行监控失败:', error);
      message.error('执行失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMonitorStatus();
    // 每30秒刷新一次状态
    const interval = setInterval(fetchMonitorStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const isRunning = monitorStatus.status === 'running';

  return (
    <div>
      <Row gutter={[16, 16]}>
        {/* 监控状态卡片 */}
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="监控状态"
              value={isRunning ? '运行中' : '已停止'}
              valueStyle={{
                color: isRunning ? '#3f8600' : '#cf1322',
              }}
              prefix={
                isRunning ? (
                  <PlayCircleOutlined style={{ color: '#3f8600' }} />
                ) : (
                  <PauseCircleOutlined style={{ color: '#cf1322' }} />
                )
              }
            />
          </Card>
        </Col>

        {/* 监控间隔卡片 */}
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="监控间隔"
              value={monitorStatus.interval}
              suffix="分钟"
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>

        {/* 上次运行时间 */}
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="上次运行"
              value={monitorStatus.last_run_time || '暂无'}
              valueStyle={{ fontSize: '14px' }}
            />
          </Card>
        </Col>

        {/* 下次运行时间 */}
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="下次运行"
              value={monitorStatus.next_run_time || '暂无'}
              valueStyle={{ fontSize: '14px' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        {/* 监控控制面板 */}
        <Col xs={24} lg={12}>
          <Card title="监控控制" extra={<Tag color={isRunning ? 'green' : 'red'}>{isRunning ? '运行中' : '已停止'}</Tag>}>
            <Space direction="vertical" style={{ width: '100%' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span>启用监控:</span>
                <Switch
                  checked={isRunning}
                  loading={loading}
                  onChange={toggleMonitor}
                  checkedChildren="开启"
                  unCheckedChildren="关闭"
                />
              </div>
              
              <Divider />
              
              <div>
                <div style={{ marginBottom: 8 }}>监控间隔设置:</div>
                <Space>
                  <InputNumber
                    min={1}
                    max={1440}
                    value={intervalValue}
                    onChange={(value) => setIntervalValue(value || 30)}
                    addonAfter="分钟"
                    style={{ width: 120 }}
                  />
                  <Button 
                    type="primary" 
                    onClick={updateInterval}
                    loading={loading}
                  >
                    更新间隔
                  </Button>
                </Space>
              </div>
              
              <Divider />
              
              <div>
                <Button
                  type="default"
                  icon={<ReloadOutlined />}
                  onClick={runMonitorNow}
                  loading={loading}
                  block
                >
                  立即执行监控
                </Button>
              </div>
            </Space>
          </Card>
        </Col>

        {/* 系统信息 */}
        <Col xs={24} lg={12}>
          <Card title="系统信息">
            <Space direction="vertical" style={{ width: '100%' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>系统版本:</span>
                <span>WBDXmonitor v1.0</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>监控平台:</span>
                <span>微博、B站、抖音、小红书</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>通知方式:</span>
                <span>钉钉机器人</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>运行模式:</span>
                <span>定时监控</span>
              </div>
            </Space>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;