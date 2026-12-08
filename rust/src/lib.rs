//! Cơm ring feature and ternary reference kernel, not a BitNet GGUF runtime.
pub fn trits(id:u8)->Option<[i8;3]>{if id>=27{return None} Some([(id/9) as i8-1,((id/3)%3) as i8-1,(id%3) as i8-1])}
pub fn symbol(t:[i8;3])->Option<u8>{if t.iter().any(|&x|!(-1..=1).contains(&x)){return None} Some((13+9*t[0]+3*t[1]+t[2]) as u8)}
pub fn ring(id:u8,position:i64)->Option<u8>{if id>=27{return None}Some(((id as i64+position.rem_euclid(27))%27) as u8)}
pub fn dot(weights:&[i8],activations:&[i8])->Option<i64>{if weights.len()!=activations.len()||weights.iter().any(|&x|!(-1..=1).contains(&x)){return None}weights.iter().zip(activations).try_fold(0i64,|a,(&w,&x)|a.checked_add(w as i64*x as i64))}
#[cfg(test)]mod tests{use super::*;#[test]fn all(){for i in 0..27{assert_eq!(symbol(trits(i).unwrap()),Some(i));assert_eq!(ring(ring(i,10).unwrap(),-10),Some(i));}assert_eq!(dot(&[-1,0,1],&[-4,3,2]),Some(6));assert_eq!(dot(&[2],&[1]),None);}}
