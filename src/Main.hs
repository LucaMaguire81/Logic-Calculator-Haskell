module Main where

import Parsing
import Data.Char (isAsciiLower, isSpace)
import Data.List (nub)
import System.IO (char8, hSetEncoding, stdin)

---------------------------------------------------------------------
-- 1. Tipo de dados para proposicoes
---------------------------------------------------------------------

type Name = Char
type Env  = [(Name, Bool)]

data Prop = Const Bool
          | Var Name
          | Not Prop
          | And Prop Prop
          | Or  Prop Prop
  deriving (Show, Eq)

---------------------------------------------------------------------
-- 2. Task 1: parser para Prop
---------------------------------------------------------------------

spaces :: Parser ()
spaces = do many (satisfy isSpace)
            return ()

prop :: Parser Prop
prop = do spaces
          t <- term
          propCont t

propCont :: Prop -> Parser Prop
propCont acc = do spaces
                  char '|'
                  spaces
                  t <- term
                  propCont (Or acc t)
               <|> return acc

term :: Parser Prop
term = do f <- factor
          termCont f

termCont :: Prop -> Parser Prop
termCont acc = do spaces
                  char '&'
                  spaces
                  f <- factor
                  termCont (And acc f)
               <|> return acc

factor :: Parser Prop
factor = do char '!'
            spaces
            p <- factor
            return (Not p)
         <|>
         do char '('
            spaces
            p <- prop
            spaces
            char ')'
            return p
         <|>
         do c <- satisfy isAsciiLower
            return (Var c)
         <|>
         do c <- satisfy (`elem` "TF")
            return (Const (c == 'T'))

---------------------------------------------------------------------
-- 3. Task 2: interpretador e classificacao
---------------------------------------------------------------------

eval :: Env -> Prop -> Bool
eval _   (Const b) = b
eval env (Var x)   = case lookup x env of
                       Just b  -> b
                       Nothing -> False
eval env (Not p)   = not (eval env p)
eval env (And p q) = eval env p && eval env q
eval env (Or  p q) = eval env p || eval env q

vars :: Prop -> [Name]
vars = go []
  where
    go acc (Const _) = acc
    go acc (Var x)   = x : acc
    go acc (Not p)   = go acc p
    go acc (And p q) = go (go acc q) p
    go acc (Or  p q) = go (go acc q) p

booleans :: Int -> [[Bool]]
booleans 0 = [[]]
booleans n = [b : bs | b <- [False, True], bs <- booleans (n - 1)]

environments :: [Name] -> [Env]
environments ns = map (zip ns) (booleans (length ns))

table :: Prop -> [(Env, Bool)]
table p = [(env, eval env p) | env <- environments (nub (vars p))]

classify :: Prop -> String
classify p
  | all snd (table p)       = "TAUTOLOGY"
  | not (any snd (table p)) = "CONTRADICTION"
  | otherwise               = "CONTINGENT"

---------------------------------------------------------------------
-- 4. Programa principal
---------------------------------------------------------------------

trim :: String -> String
trim = dropBom . f . f
  where f = reverse . dropWhile isSpace
        dropBom ('\239':'\187':'\191':rest) = rest
        dropBom s = s

main :: IO ()
main = do hSetEncoding stdin char8
          txt <- getContents
          calculator (lines txt)

calculator :: [String] -> IO ()
calculator []     = return ()
calculator (l:ls) = do putStrLn (classifyLine l)
                       calculator ls

classifyLine :: String -> String
classifyLine txt
  = case parse prop (trim txt) of
      [(p, "")] -> classify p
      _         -> "parse error; try again"
