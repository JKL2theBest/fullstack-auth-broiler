import { useState } from 'react';
import axios from 'axios';
import SnakeGame from './components/SnakeGame';
import './index.css';

function App() {
  // --- Состояние компонента ---

  // Проверяем наличие токена при первой загрузке, чтобы сохранить состояние входа
  const [isAuthenticated, setIsAuthenticated] = useState(() => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      // Важно: сразу настраиваем axios для всех будущих запросов
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      return true;
    }
    return false;
  });

  // Управляем отображаемой "страницей" с помощью состояния
  const [currentPage, setCurrentPage] = useState('main');
  
  // Состояния для управления формой: данные, ошибки, статус загрузки и результат
  const [formData, setFormData] = useState({ login: '', password: '' });
  const [errors, setErrors] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState(null);

  // --- Логика ---

  // Очищаем токен и сбрасываем состояние при выходе
  const handleLogout = () => {
    localStorage.removeItem('accessToken');
    delete axios.defaults.headers.common['Authorization'];
    setIsAuthenticated(false);
    setCurrentPage('main'); // Возвращаем на главную
  };

  // Клиентская валидация для улучшения UX. Сервер все равно проводит свою проверку.
  const validateLogin = (login) => {
    if (login.length < 3) return 'Логин должен содержать минимум 3 символа';
    if (login.length > 32) return 'Логин должен содержать максимум 32 символа';
    if (!/^[a-zA-Z0-9_.-]+$/.test(login)) {
      return 'Логин может содержать только латиницу, цифры и символы: . _ -';
    }
    return '';
  };

  const validatePassword = (password) => {
    if (password.length < 8) return 'Пароль должен содержать минимум 8 символов';
    if (!/[A-Z]/.test(password)) return 'Пароль должен содержать минимум одну заглавную букву';
    if (!/[a-z]/.test(password)) return 'Пароль должен содержать минимум одну строчную букву';
    if (!/\d/.test(password)) return 'Пароль должен содержать минимум одну цифру';
    if (!/[!@#$%^&*(),.?:{}|<>]/.test(password)) {
      return 'Пароль должен содержать минимум один специальный символ';
    }
    return '';
  };
  
  // Обрабатываем ввод и сразу же проводим валидацию
  const handleInputChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (field === 'login') {
      const error = validateLogin(value);
      setErrors((prev) => ({ ...prev, login: error }));
    } else if (field === 'password') {
      const error = validatePassword(value);
      setErrors((prev) => ({ ...prev, password: error }));
    }
  };

  // Проверяем, можно ли активировать кнопку отправки формы
  const isFormValid = () => {
    return formData.login && formData.password && !errors.login && !errors.password && !isLoading;
  };

  // Обработка отправки формы регистрации
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!isFormValid()) return;
    
    // Блокируем форму на время запроса к API
    setIsLoading(true);
    setStatus(null);

    try {
      await axios.post('/api/v1/auth/register', { login: formData.login, password: formData.password });
      setStatus({ type: 'success', message: 'Пользователь успешно создан!' });
      
      // После успеха перенаправляем на страницу входа через 2 секунды
      setTimeout(() => {
        setCurrentPage('login');
        setFormData({ login: '', password: '' });
        setErrors({});
        setStatus(null);
      }, 2000);
    } catch (error) {
      let errorMessage = 'Произошла ошибка при регистрации';
      if (error.response) {
        // Обрабатываем специфичные ошибки от сервера
        if (error.response.status === 409) { errorMessage = 'Пользователь с таким логином уже существует'; }
        else if (error.response.status === 422) { /* ... */ } 
        else { errorMessage = error.response.data.detail || errorMessage; }
      }
      setStatus({ type: 'error', message: errorMessage });
    } finally {
      // Гарантированно разблокируем форму, если не было успешной отправки
      if (status?.type !== 'success') { setIsLoading(false); }
    }
  };

  // Обработка отправки формы входа
  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    if (!isFormValid()) return;
    
    setIsLoading(true);
    setStatus(null);

    try {
      const response = await axios.post('/api/v1/auth/login', { login: formData.login, password: formData.password });
      
      const { access_token } = response.data;
      // Сохраняем токен в localStorage для сохранения сессии между перезагрузками
      localStorage.setItem('accessToken', access_token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
      setIsAuthenticated(true);

      setStatus({ type: 'success', message: 'Успешный вход в систему!' });
      setTimeout(() => {
        setCurrentPage('main');
        setFormData({ login: '', password: '' });
        setErrors({});
        setStatus(null);
        setIsLoading(false);
      }, 1500);
    } catch (error) {
      let errorMessage = 'Произошла ошибка при входе';
      if (error.response?.status === 401) {
        // Безопасность: не уточняем, что именно неверно - логин или пароль
        errorMessage = 'Неверный логин или пароль';
      }
      setStatus({ type: 'error', message: errorMessage });
      setIsLoading(false);
    }
  };

  // --- UI-Рендеринг ---

  // Рендер главной страницы в зависимости от статуса аутентификации
  const renderMainPage = () => {
    if (isAuthenticated) {
      // Вид для авторизованного пользователя
      return (
        <div className="app">
          <div className="windows-bg"></div>
          <div className="windows7-dialog dialog-main dialog-wide">
            <div className="windows7-header"><div className="windows7-icon">🎉</div>Авторизация успешна!</div>
            <div className="dialog-content">
              <h1 className="dialog-title">Вы успешно вошли в систему!</h1>
              <p className="dialog-text">Теперь вам доступен эксклюзивный контент.</p>
              
              {/* Видео */}
              <div className="video-container">
                <video 
                  className="prize-video"
                  autoPlay 
                  loop 
                  muted 
                  playsInline
                >
                  <source src="/Прикольчик.MP4" type="video/mp4" />
                  Ваш браузер не поддерживает видео.
                </video>
              </div>
              
              <div>
                <button className="windows7-button button-prize" onClick={() => setCurrentPage('snake')}>
                  🎮 Получить приз!
                </button>
                <button className="windows7-button button-margin-left" onClick={handleLogout}>
                  Выйти
                </button>
              </div>
            </div>
          </div>
        </div>
      );
    }
    // Вид для гостя
    return (
      <div className="app">
        <div className="windows-bg"></div>
        <div className="windows7-dialog dialog-main">
          <div className="windows7-header"><div className="windows7-icon">🚀</div>Система Регистрации</div>
          <div className="dialog-content">
            <h1 className="dialog-title">Добро пожаловать!</h1>
            <p className="dialog-text">Пожалуйста, войдите в систему или зарегистрируйтесь.</p>
            <div className="button-group">
              <button className="windows7-button register-button" onClick={() => setCurrentPage('register')}>
                Регистрация
              </button>
              <button className="windows7-button button-margin-left" onClick={() => setCurrentPage('login')}>
                Войти
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  };
  
 // Рендер формы регистрации с использованием CSS-классов
  const renderRegistrationForm = () => (
    <div className="app">
      <div className="windows-bg"></div>
      <div className="windows7-dialog">
        <div className="windows7-header">
          <div className="windows7-icon">👤</div>Регистрация пользователя
        </div>
        <form className="windows7-form" onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label" htmlFor="login">Логин:</label>
            <input
              type="text" id="login" className="windows7-input"
              value={formData.login} onChange={(e) => handleInputChange('login', e.target.value)}
              placeholder="Введите логин (3-32 символа)" disabled={isLoading}
            />
            {errors.login && <div className="field-error">{errors.login}</div>}
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="password">Пароль:</label>
            <input
              type="password" id="password" className="windows7-input"
              value={formData.password} onChange={(e) => handleInputChange('password', e.target.value)}
              placeholder="Введите пароль (мин. 8 символов)" disabled={isLoading}
            />
            {errors.password && <div className="field-error">{errors.password}</div>}
          </div>
          <div className="form-actions">
            <button
              type="button" className="windows7-button"
              onClick={() => setCurrentPage('main')}
            >
              ← Назад
            </button>
            <button
              type="submit"
              className={`windows7-button register-button ${isLoading ? 'disabled' : ''}`}
              disabled={!isFormValid()}
            >
              {isLoading && <span className="loading-spinner"></span>}
              Зарегистрироваться
            </button>
          </div>
          {status && (
            <div className={`status-message ${status.type === 'success' ? 'status-success' : 'status-error'}`}>
              {status.message}
            </div>
          )}
        </form>
      </div>
    </div>
  );

  // Рендер формы входа с использованием CSS-классов
  const renderLoginForm = () => (
    <div className="app">
      <div className="windows-bg"></div>
      <div className="windows7-dialog">
        <div className="windows7-header">
          <div className="windows7-icon">🔐</div>Вход в систему
        </div>
        <form className="windows7-form" onSubmit={handleLoginSubmit}>
          <div className="form-group">
            <label className="form-label" htmlFor="login">Логин:</label>
            <input
              type="text" id="login" className="windows7-input"
              value={formData.login} onChange={(e) => handleInputChange('login', e.target.value)}
              placeholder="Введите ваш логин" disabled={isLoading}
            />
            {errors.login && <div className="field-error">{errors.login}</div>}
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="password">Пароль:</label>
            <input
              type="password" id="password" className="windows7-input"
              value={formData.password} onChange={(e) => handleInputChange('password', e.target.value)}
              placeholder="Введите ваш пароль" disabled={isLoading}
            />
            {errors.password && <div className="field-error">{errors.password}</div>}
          </div>
          <div className="form-actions">
            <button
              type="button" className="windows7-button"
              onClick={() => setCurrentPage('main')}
            >
              ← Назад
            </button>
            <button
              type="submit"
              className={`windows7-button register-button ${isLoading ? 'disabled' : ''}`}
              disabled={!isFormValid()}
            >
              {isLoading && <span className="loading-spinner"></span>}
              Войти
            </button>
          </div>
          {status && (
            <div className={`status-message ${status.type === 'success' ? 'status-success' : 'status-error'}`}>
              {status.message}
            </div>
          )}
        </form>
      </div>
    </div>
  );

  // Главный рендер-метод, который выбирает, какую "страницу" показать
  return (
    <>
      {currentPage === 'main' && renderMainPage()}
      {currentPage === 'register' && renderRegistrationForm()}
      {currentPage === 'login' && renderLoginForm()}
      {/* Защита роута: игра доступна только авторизованным пользователям */}
      {currentPage === 'snake' && (isAuthenticated ? <SnakeGame onExit={() => setCurrentPage('main')} /> : renderMainPage())}
    </>
  );
}

export default App;
