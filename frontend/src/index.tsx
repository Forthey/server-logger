import ReactDOM from "react-dom/client";
import { createContext } from 'react';
import { RouterProvider } from "react-router-dom";

import UserStore from "./store/UserStore";
import { IStore } from "./types/store";
import router from "./router";
import "./index.css";


const root = ReactDOM.createRoot(
  document.getElementById("root") as HTMLElement
);

const user_store = new UserStore();

export const context = createContext<IStore>({
  user_store
});

root.render(
  <context.Provider value={{
    user_store
  }}>
    <RouterProvider router={router}/>
  </context.Provider>
);
