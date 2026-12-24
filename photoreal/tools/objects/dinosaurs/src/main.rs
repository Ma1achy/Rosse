fn main() { dinosaurs::cast::run(&std::env::args().skip(1).collect::<Vec<_>>()) }
