import request from '../utils/request'

export const login = async (payload) => {
  const user = await request.post('/user/login', payload)
  return { token: 'flask-session', user }
}

export const register = async (payload) => {
  await request.post('/user/register', payload)
  return login({ username: payload.username, password: payload.password })
}

export const logout = () => request.post('/user/logout')
export const getUserInfo = () => request.get('/user/info')
export const changePassword = (payload) => request.post('/user/change_password', payload)
