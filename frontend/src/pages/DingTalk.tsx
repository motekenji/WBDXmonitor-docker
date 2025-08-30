import React, { useState, useEffect } from 'react';
import {
  Card,
  Form,
  Input,
  Button,
  message,
  Space,
  Divider,
  Alert,
  Tag,
} from 'antd';
import {
  SaveOutlined,
  SendOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
} from '@ant-design/icons';
import axios from 'axios';

interface DingTalkConfig {
  webhook_url: string;
  enabled: boolean;
}

const DingTalk: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [testLoading, setTestLoading] = useState(false);
  const [config, setConfig] = useState<DingTalkConfig>({
    webhook_url: '',
    enabled: false,
  });
  const [connectionStatus, setConnectionStatus] = useState<'unknown' | 'success' | 'failed'>('unknown');

  const API_BASE = '/api';

  // 获取钉钉配置
  const fetchConfig = async () => {
    try {
      const response = await axios.get(`${API_BASE}/dingtalk`);
      const configData = response.data;
      // 转换后端数据格式到前端格式
      const frontendConfig = {
        webhook_url: configData.webhook || '',
        enabled: !!configData.webhook
      };
      setConfig(frontendConfig);
      form.setFieldsValue(frontendConfig);
      
      // 如果配置完整，检查连接状态
      if (frontendConfig.webhook_url) {
        setConnectionStatus('success');
      }
    } catch (error) {
      console.error('获取钉钉配置失败:', error);
      message.error('获取钉钉配置失败');
    }
  };

  // 保存钉钉配置
  const saveConfig = async (values: DingTalkConfig) => {
    setLoading(true);
    try {
      // 转换前端数据格式到后端格式
      const backendData = {
        webhook: values.webhook_url,
        secret: '',
        keyword: 'h'
      };
      await axios.put(`${API_BASE}/dingtalk`, backendData);
      message.success('钉钉配置保存成功');
      setConfig(values);
      setConnectionStatus('unknown');
    } catch (error) {
      console.error('保存钉钉配置失败:', error);
      message.error('保存配置失败');
    } finally {
      setLoading(false);
    }
  };

  // 测试钉钉连接
  const testConnection = async () => {
    const values = form.getFieldsValue();
    if (!values.webhook_url) {
      message.error('请先填写钉钉 Webhook URL');
      return;
    }

    // 先保存配置，然后测试
    setTestLoading(true);
    try {
      // 先保存当前配置
      const backendData = {
        webhook: values.webhook_url,
        secret: '',
        keyword: 'h'
      };
      await axios.put(`${API_BASE}/dingtalk`, backendData);
      
      // 然后测试连接
      const response = await axios.post(`${API_BASE}/dingtalk/test`);
      if (response.data.success) {
        message.success('钉钉连接测试成功');
        setConnectionStatus('success');
      } else {
        message.error(response.data.message || '钉钉连接测试失败');
        setConnectionStatus('failed');
      }
    } catch (error: any) {
      console.error('钉钉连接测试失败:', error);
      const errorMessage = error.response?.data?.message || '钉钉连接测试失败';
      message.error(errorMessage);
      setConnectionStatus('failed');
    } finally {
      setTestLoading(false);
    }
  };

  useEffect(() => {
    fetchConfig();
  }, []);

  const getStatusTag = () => {
    switch (connectionStatus) {
      case 'success':
        return <Tag color="green" icon={<CheckCircleOutlined />}>连接正常</Tag>;
      case 'failed':
        return <Tag color="red" icon={<ExclamationCircleOutlined />}>连接失败</Tag>;
      default:
        return <Tag color="default">未测试</Tag>;
    }
  };

  return (
    <div>
      <Card
        title={
          <Space>
            钉钉机器人配置
            {getStatusTag()}
          </Space>
        }
        extra={
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={testConnection}
            loading={testLoading}
          >
            测试连接
          </Button>
        }
      >
        <Alert
          message="配置说明"
          description={
            <div>
              <p>1. 在钉钉群中添加自定义机器人，获取 Webhook URL</p>
              <p>2. 填写 Webhook URL 后，点击"测试连接"验证配置是否正确</p>
              <p>3. 保存配置后，监控系统将通过钉钉机器人发送通知</p>
            </div>
          }
          type="info"
          showIcon
          style={{ marginBottom: 24 }}
        />

        <Form
          form={form}
          layout="vertical"
          onFinish={saveConfig}
          initialValues={config}
        >
          <Form.Item
            label="Webhook URL"
            name="webhook_url"
            rules={[
              { required: true, message: '请输入钉钉机器人的 Webhook URL' },
              { type: 'url', message: '请输入有效的 URL 地址' },
            ]}
          >
            <Input.TextArea
              placeholder="https://oapi.dingtalk.com/robot/send?access_token=..."
              rows={3}
            />
          </Form.Item>



          <Divider />

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                icon={<SaveOutlined />}
                loading={loading}
              >
                保存配置
              </Button>
              <Button
                type="default"
                icon={<SendOutlined />}
                onClick={testConnection}
                loading={testLoading}
              >
                测试连接
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>

      <Card title="使用说明" style={{ marginTop: 16 }}>
        <div>
          <h4>如何获取钉钉机器人配置：</h4>
          <ol>
            <li>
              <strong>创建钉钉群：</strong>
              <p>在钉钉中创建一个群聊，用于接收监控通知</p>
            </li>
            <li>
              <strong>添加自定义机器人：</strong>
              <p>在群设置中选择"智能群助手" → "添加机器人" → "自定义"</p>
            </li>

            <li>
              <strong>获取 Webhook URL：</strong>
              <p>完成创建后，系统会提供一个 Webhook URL，请复制到上方配置中</p>
            </li>
            <li>
              <strong>测试配置：</strong>
              <p>填写完整配置后，点击"测试连接"按钮验证配置是否正确</p>
            </li>
          </ol>
          
          <h4>通知内容：</h4>
          <p>监控系统会在检测到新内容时，通过钉钉机器人发送包含以下信息的通知：</p>
          <ul>
            <li>平台名称（微博、B站、抖音、小红书）</li>
            <li>用户信息（昵称、UID等）</li>
            <li>内容摘要</li>
            <li>发布时间</li>
            <li>内容链接</li>
          </ul>
        </div>
      </Card>
    </div>
  );
};

export default DingTalk;