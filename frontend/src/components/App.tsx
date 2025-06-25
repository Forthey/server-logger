import { useContext, useEffect } from "react";
import { useNavigate } from 'react-router-dom';

import { context } from "../index";


function App() {
  const navigate = useNavigate();

  const { user_store } = useContext(context);
  
  useEffect(() => {
      user_store.refresh().then(() => {
          if (!user_store.is_auth) {
              navigate("/auth");
          }
      });
  }, [user_store, user_store.is_auth, navigate]);

  return (
    <>Тест авторизации</>
  );
}

export default App;
