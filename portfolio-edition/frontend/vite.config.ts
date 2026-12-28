import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
const proxy={'/api':{target:'http://127.0.0.1:'+(process.env.GHAR_API_PORT || '8000'),changeOrigin:true,rewrite:(path:string)=>path.replace(/^\/api/,'')}};
export default defineConfig({plugins:[react()],server:{port:5173,proxy},preview:{port:4173,proxy}});
