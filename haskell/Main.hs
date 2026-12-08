module Main where
import Control.Monad (unless)
import System.Exit (die)
trits :: Int -> Maybe [Int]
trits i | i >= 0 && i < 27 = Just [i `div` 9-1,(i `div` 3) `mod` 3-1,i `mod` 3-1]
        | otherwise = Nothing
symbol :: [Int] -> Maybe Int
symbol [a,b,c] | all (`elem` [-1,0,1]) [a,b,c] = Just (13+9*a+3*b+c)
symbol _ = Nothing
ring :: Int -> Integer -> Maybe Int
ring i p | i >= 0 && i < 27 = Just (fromInteger ((toInteger i+p) `mod` 27))
         | otherwise = Nothing
main :: IO ()
main = do
  unless (all (\i -> (trits i >>= symbol) == Just i && (ring i 11 >>= \j -> ring j (-11)) == Just i) [0..26]) (die "invariant failed")
  putStrLn "Cơm: 27 symbol and ring invariants passed"
