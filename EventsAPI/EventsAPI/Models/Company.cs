using System.ComponentModel.DataAnnotations;

namespace EventsAPI.Models
{
    public class Company
    {
        public Guid Id { get; set; } = Guid.NewGuid();
        
        [Required]
        [MaxLength(255)]
        public string Name { get; set; }
        
        public List<User> Managers { get; set; } = new();
        public List<Event> Events { get; set; } = new();
    }
}