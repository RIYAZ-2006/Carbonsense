import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Sidebar from './Sidebar';
import styles from './AppShell.module.css';

export default function AppShell() {
  const { user, loading } = useAuth();

  if (loading) return (
    <div className={styles.loader}>
      <span className={styles.pulse} />
    </div>
  );
  if (!user) return <Navigate to="/login" replace />;

  return (
    <div className={styles.shell}>
      <Sidebar />
      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}
