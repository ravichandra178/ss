import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import AppShell from './AppShell.jsx';

const rootElement = document.getElementById('root');

if (!rootElement) throw new Error('Missing root element');

createRoot(rootElement).render(
	<StrictMode>
		<AppShell />
	</StrictMode>,
);