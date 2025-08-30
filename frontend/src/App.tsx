import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Platforms from './pages/Platforms';
import DingTalk from './pages/DingTalk';
import Logs from './pages/Logs';
import './App.css';

function App() {
  return (
    <ConfigProvider locale={zhCN}>
      <Router>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={
            <Layout>
              <Dashboard />
            </Layout>
          } />
          <Route path="/platforms" element={
            <Layout>
              <Platforms />
            </Layout>
          } />
          <Route path="/dingtalk" element={
            <Layout>
              <DingTalk />
            </Layout>
          } />
          <Route path="/logs" element={
            <Layout>
              <Logs />
            </Layout>
          } />
        </Routes>
      </Router>
    </ConfigProvider>
  );
}

export default App;
