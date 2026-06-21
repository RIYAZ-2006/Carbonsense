import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Plus,
  BarChart2,
  Zap,
  MessageSquare,
  Bot,
  LogOut,
  Leaf,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import styles from './Sidebar.module.css';

const NAV = [
  { to: '/dashboard',  icon: LayoutDashboard, label: 'Dashboard'  },
  { to: '/log',        icon: Plus,             label: 'Log Activity'},
  { to: '/predict',    icon: BarChart2,         label: 'Predict'    },
  { to: '/simulate',   icon: Zap,              label: 'Simulate'   },
  { to: '/advisor',    icon: Bot,              label: 'AI Advisor' },
  { to: '/interview',  icon: MessageSquare,    label: 'Interview'  },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <aside className={styles.sidebar}>
      <div className={styles.logo}>
        <Leaf size={20} className={styles.logoIcon} />
        <span>CarbonSense</span>
      </div>

      <nav className={styles.nav}>
        {NAV.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `${styles.link} ${isActive ? styles.active : ''}`
            }
          >
            <Icon size={16} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className={styles.footer}>
        <div className={styles.userBadge}>
          <div className={styles.avatar}>
            {user?.name?.[0]?.toUpperCase() ?? '?'}
          </div>
          <div className={styles.userInfo}>
            <div className={styles.userName}>{user?.name}</div>
            <div className={styles.userEmail}>{user?.email}</div>
          </div>
        </div>
        <button className={styles.logoutBtn} onClick={handleLogout}>
          <LogOut size={15} />
        </button>
      </div>
    </aside>
  );
}
