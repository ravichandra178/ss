import { createRoot } from 'react-dom/client';
import { BrowserRouter, RouterProvider } from 'react-router-dom';
import App from './pages/App';

const container = document.getElementById('root');
createRoot(container, <RouterProvider router={App} />);