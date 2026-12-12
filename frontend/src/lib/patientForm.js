// Shared client-side validation for patient profile forms (patient profile + admin edit).
export function validatePatient(f, err) {
  Object.keys(err).forEach((k) => delete err[k])
  if (!f.full_name || f.full_name.trim().length < 2) err.full_name = 'Enter the full name.'
  if (f.age !== null && f.age !== '' && f.age !== undefined && !(f.age >= 0 && f.age <= 130)) err.age = '0 to 130.'
  if (f.phone && !/^[0-9+\- ]{7,20}$/.test(f.phone)) err.phone = 'Enter a valid phone number.'
  if (f.email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email)) err.email = 'Enter a valid email.'
  return !Object.keys(err).length
}

export const patientBody = (f) => ({
  full_name: f.full_name.trim(), age: f.age === '' || f.age === undefined ? null : f.age, gender: f.gender || null,
  phone: f.phone || null, email: f.email || null, address: f.address || null, blood_group: f.blood_group || null,
})
