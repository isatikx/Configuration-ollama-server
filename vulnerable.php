<?php
$conn = mysqli_connect("localhost", "root", "", "users_db");

// f1 : injection SQL (On prend l'id directement depuis l'URL sans vérifier xD ) 
$id = $_GET['id']; 
$query = "SELECT username FROM users WHERE id = $id";
$result = mysqli_query($conn, $query);

// f2 : xss (On affiche le nom sans échapper les caractères html maissss ouiii pourquoi pas on est des oufs!)
$name = $_GET['name'];
?>
<html>
<body>
    <h1>Profil de l'utilisateur</h1>
    <p>Bienvenue, <?php echo $name; ?></p> 
</body>
</html>